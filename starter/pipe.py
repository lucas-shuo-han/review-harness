"""Session pipeline. python pipe.py <ID> <stage> [...stages]
PDF stages: outline sections figs assemble audit fix
Web stages: story webtext widgets build webaudit webfix
The strong chat model writes every published sentence AND answers the structure/audit stages (fenced Markdown);
the local model draws figures (DeepSeek) and widgets (DeepSeek by default, GLM optional).
Pluggable: WEB_CHAT_JS = any adapter implementing `send <site> <prompt-file> <out-file> --timeout N [--title t | --delete] [--no-model]`
(prints SAVED + writes the reply to <out-file>); q.js = any CLI wrapper printing the model's answer to stdout.
Default backend is Gemini web for the chat (ChatGPT is never called unless ALLOW_GPT=1 is set explicitly)."""
import hashlib
import shutil
import json, os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

sys.stdout.reconfigure(encoding='utf8', line_buffering=True)
R = Path(__file__).resolve().parent
HOME = Path.home()
def _first_existing(*ps):
    for p in ps:
        if p and Path(p).exists(): return str(p)
    return str(ps[0])
CHAT = _first_existing(os.environ.get('WEB_CHAT_JS'), HOME / '.qoder-cn/skills/chat/web_chat.js', HOME / '.claude/skills/chat/web_chat.js', HOME / '.Codex/skills/chat/web_chat.js')
CFG = {}
for _cfgp in sorted((R / 'configs').glob('*.json')):
    try:
        _cfg = json.loads(_cfgp.read_text(encoding='utf8'))
        if 'id' in _cfg:
            CFG[_cfg['id']] = _cfg
    except Exception as _e:
        print('config error', _cfgp.name, _e)


def rd(p): return Path(p).read_text(encoding='utf8')
def wr(p, t): Path(p).parent.mkdir(parents=True, exist_ok=True); Path(p).write_text(t, encoding='utf8', newline='\n')


def _pid_alive(pid):
    try: os.kill(pid, 0)
    except PermissionError: return True
    except Exception: return False
    return True


class lock:
    """Mutex directory holding the owner PID; a lock left behind by a killed or timed-out run is reclaimed automatically."""
    def __init__(s, n): s.d = R / f'.lock-{n}'
    def __enter__(s):
        t = time.time()
        while True:
            try:
                s.d.mkdir()
                try: (s.d / 'pid').write_text(str(os.getpid()))
                except OSError: pass
                return
            except FileExistsError:
                try:
                    pid = int((s.d / 'pid').read_text().strip())
                    if not _pid_alive(pid):
                        print(f'stale lock {s.d.name}: pid {pid} is gone, reclaiming')
                        (s.d / 'pid').unlink(missing_ok=True); s.d.rmdir(); continue
                except FileNotFoundError:
                    try:  # crashed between mkdir and writing pid: only reclaim once clearly old
                        if time.time() - s.d.stat().st_mtime > 60:
                            s.d.rmdir(); print(f'stale lock {s.d.name}: no pid file, reclaiming'); continue
                    except OSError: pass
                except (OSError, ValueError): pass
                if time.time() - t > 5400: raise RuntimeError(f'lock {s.d} held too long (if no pipeline is running, delete {s.d})')
                time.sleep(4)
    def __exit__(s, *a):
        try:
            (s.d / 'pid').unlink(missing_ok=True); s.d.rmdir()
        except OSError: pass


MAX_PROMPT = 17500  # Gemini-based web chat refuses inputs of ~20K chars; keep every prompt below this


def clean_reply(t):
    """Drop Gemini web UI labels that leak into the copied reply text."""
    return '\n'.join(l for l in t.split('\n') if l.strip() not in ('Show code', 'Gemini said')).strip('\n')


def unfence(t):
    m = re.search(r'(?:```|~~~)markdown\s*\n(.*?)\n(?:```|~~~)\s*$', t.strip(), re.S)
    return m.group(1) if m else t


def split_chunks(t, n=15600):
    """Split long text on section/figure/widget boundaries into chunks of at most n chars."""
    units = [p for p in re.split(r'(?=\\section\*?\{|\\subsection\*?\{|\n--- D\d|\n--- W\d|<section|\n## )', t) if p.strip()]
    chunks, cur = [], ''
    for u in units:
        while len(u) > n:
            cut = u.rfind('\n\n', 0, n)
            if cut < n // 2: cut = n
            if cur: chunks.append(cur); cur = ''
            chunks.append(u[:cut]); u = u[cut:]
        if cur and len(cur) + len(u) > n: chunks.append(cur); cur = ''
        cur += u
    if cur.strip(): chunks.append(cur)
    return chunks


def active_figures(body, directory):
    # Assembled sheets reference figures explicitly. Keep standalone --figs
    # compatible with hand-written sheets that use other LaTeX conventions.
    names = set(re.findall(r'\\input\{figs/(D\d+)(?:\.tex)?\}', body))
    if not names and not (directory.parent.parent / 'outline.md').exists():
        return sorted(directory.glob('D*.tex'))
    return [directory / (name + '.tex') for name in sorted(names)]


def parse_story(path):
    o = re.sub(r'^# ([1-4]\.)', r'## \1', rd(path), flags=re.M)
    i2 = re.search(r'^## 2\.', o, re.M).start()
    i3 = re.search(r'^## 3\.', o, re.M).start()
    g = re.search(r'^## 4\.', o, re.M)
    i4 = g.start() if g else len(o)
    sections = parts(o[i2:i3], r'### S\d\. ')
    if not sections or any(int(x[5]) != i for i, x in enumerate(sections, 1)):
        raise RuntimeError('Expected consecutive sections starting at S1 in ' + str(path))
    return o[:i2], sections, {x[4:6]: x for x in parts(o[i3:i4], r'### W\d\. ')}, o[i4:]


def active_widgets(wdir):
    story = wdir.parent / 'story.md'
    if story.exists():
        return [wdir / (name + '.html') for name in parse_story(story)[2]]
    return sorted((p for p in wdir.glob('W*.html') if re.fullmatch(r'W\d+\.html', p.name)),
                  key=lambda p: int(p.stem[1:]))


def widget_text(wdir):
    """Compact audit view of the interactive widgets: rendered visible text + control inventory (via wtext.cjs, headless) + spec incl. numeric acceptance cases."""
    wdir = Path(wdir)
    if not wdir.is_dir(): return ''
    ws = active_widgets(wdir)
    if not ws: return ''
    rendered = {}
    try:
        r = subprocess.run(['node', str(R / 'wtext.cjs'), str(wdir), *(p.name for p in ws)], cwd=str(R), capture_output=True, text=True, encoding='utf8', errors='replace', timeout=240)
        if r.returncode == 0 and r.stdout.strip().startswith('{'): rendered = json.loads(r.stdout)
        else: print('wtext.cjs failed:', (r.stderr or r.stdout)[-300:])
    except Exception as _e:
        print('wtext.cjs failed:', _e)
    out = []
    for p in ws:
        k = p.stem; spec = wdir / (k + '.spec.md'); rr = rendered.get(k, {})
        body = re.sub(r'<(style|script)\b[^>]*>.*?</\1>', ' ', rd(p), flags=re.S | re.I)
        body = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', body)).strip()[:600]
        out.append(f'\n--- {k} WIDGET (what a student sees at load; interactive widget, JS not shown)\nvisible text: {rr.get("text") or body}\ncontrols: {rr.get("controls", "")}\n'
                   + (f'--- {k} SPEC (required behaviour and numeric acceptance cases)\n{rd(spec).strip()}\n' if spec.exists() else ''))
    return ''.join(out)


def fingerprint(*values):
    return hashlib.sha256(json.dumps(values).encode()).hexdigest()


def adapter(path):
    path = Path(path)
    return str(path), hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None


def cached(out, key, editable=False):
    """Only editable drafts may diverge from the generated answer."""
    try:
        text = rd(out)
        stamp = rd(str(out) + '.cache')
        if text.strip() and stamp == (key if editable else fingerprint(key, text)):
            return text
    except (FileNotFoundError, UnicodeDecodeError):
        pass
    return None


def publish(out, text, key, editable=False):
    if not text.strip():
        raise RuntimeError(f'empty response for {out}')
    stamp = Path(str(out) + '.cache')
    if editable and out.is_file() and out.read_bytes() != text.encode():
        shutil.copyfile(out, str(out) + '.previous')
    stamp.unlink(missing_ok=True)
    wr(out, text)
    wr(stamp, key if editable else fingerprint(key, text))


def chat(site, prompt, out, title=None, *, editable=False):
    """send a prompt file; returns text. 'gpt' stages (outline/audit/story/webaudit) go to Gemini as fenced Markdown unless ALLOW_GPT=1."""
    out = Path(out)
    site0 = site
    if site == 'gpt' and os.environ.get('ALLOW_GPT', '0') != '1': site = 'gemini'
    want_md = site0 == 'gpt' and site == 'gemini'  # structured Markdown stage answered by Gemini
    src = prompt
    if want_md:
        src = Path(str(prompt) + '.gem.md'); wr(src, rd(prompt) + '\n\nFormat: put your ENTIRE answer, from the first heading to the last line, inside ONE ~~~markdown fenced code block (raw Markdown source, headings with #, math in $...$). Nothing outside it.')
    if site == 'gemini' and len(rd(src)) > MAX_PROMPT:
        raise RuntimeError(f'prompt {prompt} is {len(rd(src))} chars (> {MAX_PROMPT}): Gemini refuses ~20K+ inputs; shrink/split it first')
    if site == 'gpt' and 6000 < len(rd(src)) < 20600:  # typing this much times out; past 20K the sender pastes instead
        q = Path(str(prompt) + '.pad.md'); wr(q, rd(src) + '\n' + (' ' * 99 + '\n') * ((20700 - len(rd(src))) // 100 + 1)); src = q
    key = fingerprint(site, want_md, title, rd(src), adapter(CHAT))
    hit = cached(out, key, editable)
    if hit is not None: return hit
    for n in range(6 if site == 'gpt' else 4):
        with lock(site):
            raw = out.with_suffix('.raw')
            base = ['node', CHAT, 'send', site, str(src), str(raw), '--timeout', '30' if site == 'gpt' else '10']
            base += (['--title', title] if (site == 'gpt' and title) else ['--delete'])
            cmd = base
            for m in range(8):  # model picker missing/renamed: fall back to --no-model (skip model selection)
                raw.unlink(missing_ok=True)
                r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf8', errors='replace')
                log = (r.stdout or '') + (r.stderr or '')
                if 'google.com/sorry' in log or '/sorry/index' in log:
                    wr(out.with_suffix('.log'), log)
                    raise RuntimeError(f'Gemini is rate-limited by Google (google.com/sorry) while sending {Path(prompt).name}. Wait 30-60+ min (do not retry in a loop; do not switch to GPT), then rerun the same command: finished outputs are skipped.')
                if not re.search(r'no model picker|no menu item|no effort slider|effort is', log): break
                if '--no-model' not in cmd:
                    cmd = base + ['--no-model']; continue
                time.sleep(15)
            wr(out.with_suffix('.log'), log)
            if 'SAVED' in log and site == 'gemini' and raw.exists() and len(rd(raw)) < 400 and 'NO ERRORS' not in rd(raw) and re.search(r"encounter|error|try again|something else|can't help|unable", rd(raw), re.I):
                log += '\nrefused: ' + rd(raw)[:80].replace('\n', ' ')
            elif 'SAVED' in log:
                if not raw.is_file() or not rd(raw).strip():
                    raise RuntimeError(f'adapter reported SAVED without a fresh reply for {prompt}')
                reply = rd(raw)
                if site == 'gpt' and title:  # untitled chats are already deleted: nothing to re-read
                    u = re.findall(r'https://chatgpt\.com/c/[0-9a-f-]+', log)[-1]
                    with TemporaryDirectory(dir=out.parent) as tmp:
                        dump = Path(tmp) / out.name
                        subprocess.run(['node', str(R / 'dump.js'), u, str(dump)], capture_output=True)
                        if dump.exists() and dump.stat().st_size > 5: reply = dedupe(rd(dump))
                elif want_md: reply = unfence(re.sub(r'^\s*(Markdown|Plaintext|~~~markdown)\s*\n', '', clean_reply(reply)))
                elif site == 'gemini': reply = clean_reply(reply)
                publish(out, reply, key, editable)
                print('chat ok', site, out.name, out.stat().st_size); return rd(out)
        print('chat retry', site, out.name, log.strip().split('\n')[-1][:160]); time.sleep(25)
    raise RuntimeError(f'{site} failed for {prompt}')


def dedupe(t):
    seen, keep = set(), []
    for l in t.split('\n'):
        if re.match(r'#{2,3} [A-Z]?\d+[.:]', l):
            if l in seen: break
            seen.add(l)
        keep.append(l)
    return re.sub(r'<(FileCite|Cite)[^>]*/>', '', '\n'.join(keep))


def qoder(model, prompt, cwd, log, timeout_ms=None, retries=2):
    env = dict(os.environ)
    if timeout_ms: env['QODER_TIMEOUT'] = str(int(timeout_ms))  # ms; q.js default 30 min
    for n in range(retries):
        r = subprocess.run(['node', str(R / 'q.js'), model, str(prompt), str(cwd)], cwd=cwd, env=env, capture_output=True, text=True, encoding='utf8', errors='replace')
        wr(log, (r.stdout or '') + (r.stderr or ''))
        if r.returncode == 0: return rd(log)
        if re.search(r'\b403\b', rd(log)) and 'SIGTERM' not in rd(log): raise RuntimeError('Qoder quota (403)')
        print('qoder retry', prompt)
    raise RuntimeError(f'qoder failed {prompt}')


def generate_assets(model, prompt, cwd, log, inputs, outputs, timeout=None):
    """Run Qoder in a fresh workspace so old files cannot satisfy a failed generation."""
    sources = {name: rd(cwd / name) for name in inputs}
    key = fingerprint(model, timeout, rd(prompt), sources, outputs, adapter(R / 'q.js'),
                      os.getenv('QODERCLICN'), os.getenv('QODER_MODEL_DS'), os.getenv('QODER_MODEL_GLM'))
    hit = cached(log, key)
    if hit is not None and all((cwd / name).is_file() and (cwd / name).stat().st_size for name in outputs):
        return hit
    with TemporaryDirectory(dir=cwd) as tmp:
        stage = Path(tmp)
        for name, text in sources.items(): wr(stage / name, text)
        for name in outputs: (stage / name).parent.mkdir(parents=True, exist_ok=True)
        try:
            report = qoder(model, prompt, stage, stage / log.name, timeout_ms=timeout, retries=1 if timeout else 2)
        except RuntimeError:
            if model != 'glm': raise
            print(f'{prompt.name}: glm failed — falling back to DeepSeek')
            for name in outputs: (stage / name).unlink(missing_ok=True)
            report = qoder('ds', prompt, stage, stage / log.name)
        for name in outputs:
            if not (stage / name).is_file() or not (stage / name).stat().st_size:
                raise RuntimeError(f'Qoder did not produce {name}')
        Path(str(log) + '.cache').unlink(missing_ok=True)
        for name in outputs:
            target = cwd / name
            if target.exists(): shutil.copyfile(target, str(target) + '.previous')
            (stage / name).replace(target)
        publish(log, report or 'Generated ' + ', '.join(outputs), key)
        return report


def block(t, lang):
    m = re.search(r'```' + lang + r'[^\n]*\n(.*?)```', t, re.S)
    if m: return m[1].strip()
    t = re.sub(r'^\s*(HTML|Code snippet|LaTeX|Plaintext)\s*\n', '', t)
    return t.split('END OF SECTION')[0].strip()


def pairs(t): return re.findall(r'^OLD: (.*?)\s*\nNEW: (.*?)\s*$', t, flags=re.M)
def parts(t, pat): return [x for x in re.split(r'(?=^' + pat + r')', t, flags=re.M) if re.match(pat, x)]


def fixu(t):
    for a, b in (('\u2014', '---'), ('\u2013', '--'), ('\u2019', "'"), ('\u2018', '`'), ('\u201c', '``'), ('\u201d', "''"), ('\u2192', '$\\to$'), ('\u2026', '\\ldots{}')): t = t.replace(a, b)
    return t


def compile_tex(d, name):
    env = dict(os.environ)
    env.setdefault('TECTONIC_CACHE_DIR', os.environ.get('TECTONIC_CACHE_DIR') or ('D:/tectonic_cache' if Path('D:/tectonic_cache').exists() else str(HOME / '.cache' / 'tectonic')))
    tbin = os.environ.get('TECTONIC') or ('D:/miniconda/Library/bin/tectonic.exe' if Path('D:/miniconda/Library/bin/tectonic.exe').exists() else 'tectonic')
    r = subprocess.run([tbin, name], cwd=d, env=env, capture_output=True, text=True, encoding='utf8', errors='replace')
    bad = [l for l in (r.stderr + r.stdout).split('\n') if re.search(r'^error|overfull', l, re.I)]
    print('tectonic', name, 'rc', r.returncode, *dict.fromkeys(bad), sep='\n  ')
    return r.returncode


class Pipe:
    def __init__(s, i):
        s.id, s.c = i, CFG[i]; s.W = R / 'work' / i; s.web = s.W / 'web'; s.P = R / 'templates'

    # ---------- PDF ----------
    def outline(s):
        c = s.c; notes = '\n\n'.join(rd(p) for p in sorted(s.W.glob('notes0?.md'))); wr(s.W / 'notes_all.md', notes)
        wr(s.W / 'outline_prompt.md', f'''=== NOTES ===
{notes}

=== TASK ===
Above: distilled notes for the {c['cdesc']} final review on {c['topic']} (from a tutoring chat or the official course materials; USER #n = the student's turn when present).
Design the OUTLINE of a print review sheet for two students preparing the final together: at most {c['pages']} US-Letter pages, two columns, 10pt, short numbered items, star on cheat-sheet candidates, small black-and-white TikZ diagrams, no headers/footers/cover/TOC.
{c['extra']}
- Organize by the real course/exam structure, not source order; one sentence per section on how it follows from the previous one.
- {c['secs']} sections, each heading exactly "## {c['L']}1. Title" ({c['L']}2, ...). Items "### {c['L']}1.1 ★ name" (2–5 per section): what it must state (formulas/definitions, correct and complete), which confusion, pitfall or worked example from the notes to include, star or not. Correct any error in the notes.
- Word budget per section (total about {c['words']} words in the FINAL sheet). Keep this OUTLINE itself short: at most ~1,100 words, each item 1-2 lines (what it must state, which example/pitfall, star).
- Then "## Diagram plan": at most {c['nfig']} diagrams D1.., each one line: id, item it belongs to, exactly what it shows.
- Then "## Coverage gaps": exam-relevant topics missing from the notes; absorb the important ones into the items above.
Plain Markdown only (no cards/SVG/JSX), English, outline only, no prose, no layout notes, no links.''')
        pr = rd(s.W / 'outline_prompt.md')
        print(f'outline prompt: {len(pr)} chars (limit {MAX_PROMPT}); notes: {len(notes)} chars')
        if len(pr) > MAX_PROMPT:
            raise RuntimeError(f'outline prompt is {len(pr)} chars (> {MAX_PROMPT}): rewrite work/{s.id}/notes00.md as a compact digest (<= ~10K chars) and rerun')
        o = chat('gpt', s.W / 'outline_prompt.md', s.W / 'outline.md', f'[{s.id}] outline', editable=True)
        print(*[l for l in o.split('\n') if l.startswith('## ')], sep='\n')

    def secs(s): o = rd(s.W / 'outline.md'); return parts(o[:o.index('## Diagram plan')], rf"## {s.c['L']}\d\. ")
    def diag(s): o = rd(s.W / 'outline.md'); return o[o.index('## Diagram plan'):].split('## Coverage')[0]

    def sections(s):
        c = s.c; d = s.diag()
        def one(x):
            k = x[4]; f = s.W / f'gem/{k}.md'
            wr(f, f'''You are writing one section of a printed {c['cdesc']} final-review sheet on {c['topic']}, for two students who will turn it into a cheat sheet. The section outline below was planned by another model; follow it (items, ids, stars, budget) but write the final text yourself.

Output: LaTeX body only for this section, inside one ```latex code block, then the words END OF SECTION after the block.
- Start with \\section{{{c['L']}{k}. TITLE}} then one italic sentence linking to the previous section.
- Items inside one \\begin{{itemize}}...\\end{{itemize}}: \\item[\\textbf{{{c['L']}{k}.1}}$^\\star$] \\textbf{{Short name.}} text. Put $^\\star$ only on starred items.
- The column is only 8.4 cm wide: break long equations with align* or split; tables at most 3 short columns using tabular with p{{}} widths. \\texttt{{}} for code or bit strings.
- Short labelled lines: \\textit{{Pitfall:}}, \\textit{{Why:}}, \\textit{{Example:}}.
- Where a diagram belongs, write a single line %FIG: Dk (another tool draws it). Do not write TikZ.
- Plain, precise English. No filler, no headings beyond \\section, no mention of the chat or USER #n; phrase confusions as general pitfalls. Respect the budget. Check every formula and number.

=== SECTION OUTLINE ===
{x}
=== DIAGRAM PLAN (for reference) ===
{d}

Write the section now.''')
            chat('gemini', f, s.W / f'gem/{k}.out.md', editable=True)
        for x in s.secs(): one(x)

    def figs(s):
        wr(s.W / 'diagrams.md', s.diag()); (s.W / 'tex/figs').mkdir(parents=True, exist_ok=True)
        wr(s.W / 'tex/preamble.tex', rd(R / 'templates' / 'preamble.tex'))
        want = sorted(set(re.findall(r'\bD(\d+)\b', s.diag())), key=int)
        if not want: return
        t = rd(R / 'templates' / 'ds_figs.txt').replace('(six diagram specs D1..D6)', '(the diagram specs D1, D2, ...)')
        wr(s.W / 'ds_figs.txt', t + '\nCheck every number and formula shown in a figure. No label may overlap a line or another label: render figtest.pdf to PNG (python, fitz) and look at the geometry. Every bracket/arrow must point at exactly what its label says.\n')
        print(generate_assets('ds', s.W / 'ds_figs.txt', s.W, s.W / 'ds_figs.log',
                              ['diagrams.md', 'tex/preamble.tex'], [f'tex/figs/D{d}.tex' for d in want])[-600:])

    def assemble(s):
        c = s.c; used = []
        planned = set(re.findall(r'\bD(\d+)\b', s.diag()))
        body = ''
        for x in s.secs():
            k = x[4]; t = block(rd(s.W / f'gem/{k}.out.md'), 'latex')
            t = re.sub(r'\\section\*?\{(' + c['L'] + r'\d\. ?)?', lambda m: f"\\section*{{{c['L']}{k}. ", t, count=1)
            def f(m):
                n = re.search(r'\bD(\d+)\b', m[0])
                if not n or n[1] not in planned or n[1] in used: return ''
                if not (s.W / f'tex/figs/D{n[1]}.tex').is_file():
                    raise RuntimeError(f'Missing figure D{n[1]}.tex')
                used.append(n[1]); return f'\\begin{{center}}\\input{{figs/D{n[1]}}}\\end{{center}}'
            body += re.sub(r'^\s*%FIG:.*$', f, t, flags=re.M) + '\n\n'
        pre = rd(R / 'templates' / 'sheet_base.tex')
        pre = pre.replace('%%TITLE%%', f"{c['course']} Final Review \\textemdash{{}} " + c['name'].replace('&', '\\&'))
        body = fixu(body)
        pre = pre.replace('\\begin{document}', '\\usepackage{array}\n\\setlist[itemize,1]{nosep,itemsep=2pt,leftmargin=0pt,labelindent=0pt,labelwidth=!,itemindent=!,labelsep=.4em,align=left}\n\\begin{document}', 1)
        sheet = s.W / f"tex/{c['tex']}.tex"
        source = pre + body + '\\end{document}\n'
        key = fingerprint(source)
        if cached(sheet, key, editable=True) is None:
            publish(sheet, source, key, editable=True)
        print('figures used', used, 'of', sorted(planned))
        s.tex()

    def tex(s):
        n = s.c['tex']
        directory = s.W / 'tex'
        pdf = directory / (n + '.pdf')
        with TemporaryDirectory(dir=directory) as tmp:
            previous = Path(tmp) / pdf.name
            if pdf.exists(): pdf.replace(previous)
            try:
                if compile_tex(directory, n + '.tex') or not pdf.is_file() or not pdf.stat().st_size:
                    raise RuntimeError(f'failed to compile {n}.tex into a fresh PDF')
                import fitz
                with fitz.open(pdf) as document:
                    print('pages', document.page_count)
                    for i, page in enumerate(document):
                        page.get_pixmap(dpi=85).save(directory / f'pg{i+1}.png')
            except BaseException:
                if previous.exists(): previous.replace(pdf)
                else: pdf.unlink(missing_ok=True)
                raise

    def audit(s):
        c = s.c
        body = rd(s.W / f"tex/{c['tex']}.tex"); i = body.find('\\begin{document}')
        if i >= 0: body = body[i + len('\\begin{document}'):]
        figs = '\n'.join('--- ' + p.name + '\n' + rd(p) for p in active_figures(body, s.W / 'tex/figs'))
        chunks = split_chunks(body + '\n\n=== FIGURES ===\n' + figs, 15600)
        res = []
        for k, ch in enumerate(chunks):
            pf = s.W / f'audit_p{k+1}.md'; of = s.W / f'audit{k+1}.md'
            wr(pf, f"""This is part {k+1} of {len(chunks)} of a {c['cdesc']} final-review sheet on {c['topic']} (LaTeX body, with its TikZ figures). Audit every formula, derivation, sign, numeric example, table entry, and what each figure shows. List each problem as "### A1. item id — title" (under "## A. Definitely wrong") or "### B1. ..." (under "## B. Imprecise, worth fixing": only what could mislead on an exam): Source: the exact LaTeX substring (verbatim, ONE line, in backticks); Why; Corrected: shortest LaTeX wording. Put figure problems under "## F. Figures" as "### F1. Dk". Other parts are not shown, so do not report missing cross-references. If nothing is wrong in this part, say NO ERRORS. Plain Markdown only, no cards/SVG/JSX. End with counts.

=== PART {k+1}/{len(chunks)} ===
{ch}""")
            res.append(chat('gpt', pf, of, f'[{s.id}] PDF audit {k+1}'))
        wr(s.W / 'audit.md', '\n\n'.join(res))
        print(*res, sep='\n--- part ---\n')

    def _fix(s, audit, pre, files, lang, what):
        bl = parts(rd(audit), r'### [AB]\d+[.:]')
        if not bl: print('nothing to fix'); return
        P = []
        for i in range(0, len(bl), 8):
            f = Path(pre + f'{i//8}.md')
            wr(f, f'''Below is a correctness audit of {what}. You wrote that text. Fix every point with the smallest wording change, keeping the terse, precise style ({lang} source).
Output only replacement pairs, all inside ONE ```text code block (raw source, not rendered), each as:
OLD: <an exact substring of the quoted Source, verbatim, one line, long enough to be unique>
NEW: <its replacement, one line>
(blank line between pairs; OLDs must not overlap). Then a final line: DONE-DONE

=== AUDIT ===
''' + ''.join(re.split(r'^## ', b, flags=re.M)[0] for b in bl[i:i+8]))
            P += pairs(chat('gemini', f, f.with_suffix('.out.md')))
        T = {f: rd(f) for f in files}; ok = 0
        applied = Path(pre + 'applied.cache')
        # An OLD string can also occur inside NEW. Do not replay a completed edit.
        def state(): return fingerprint(P, [(str(f), t) for f, t in T.items()])
        if applied.exists() and rd(applied) == state(): return
        for a, b in P:
            hit = [f for f in T if T[f].count(a) == 1]
            if len(hit) == 1: T[hit[0]] = T[hit[0]].replace(a, b); ok += 1
            else: print('MISS', len(hit), a[:300], '\n  ->', b[:300])
        for f in T: wr(f, T[f])
        wr(applied, state())
        print(f'applied {ok}/{len(P)} pairs for {len(bl)} findings')

    def fix(s):
        f = s.W / f"tex/{s.c['tex']}.tex"; wr(s.W / f"tex/{s.c['tex']}.pre_fix.tex", rd(f))
        s._fix(s.W / 'audit.md', str(s.W / 'gem/fix'), [f], 'LaTeX', f"a {s.c['course']} LaTeX review sheet"); s.tex()

    # ---------- WEB ----------
    def story(s):
        c = s.c
        wr(s.web / 'story_p.md', f'''=== DESIGN RULES (approved rules of our review pages; reuse, do not redesign) ===
{rd(R / 'templates' / 'design_rules.md')}

=== REVIEW SHEET OUTLINE (the audited plan of the print sheet; write the web storyboard from it) ===
{rd(s.W / 'outline.md')}

=== TASK ===
Plan the WEB version of this {c['cdesc']} review sheet as ONE coherent, scrollable learning page (not slides, not a quiz app). One story: {c['story']}. A student reading top to bottom should understand why each idea exists. Nothing beyond the course's exam scope. {c['extra']}
Output the STORYBOARD only (Markdown, English, no prose, no cards/SVG/JSX):
## 1. Narrative spine — 5–8 sentences.
## 2. Section storyboard — {c['wsecs']} sections, each heading exactly "### S1. Title". For each: opening question; key results (formulas in LaTeX); sheet items and pitfalls absorbed; check-yourself question with answer; word budget (total about {c['wwords']}); widget hosted, if any.
## 3. Widgets — at most {c['nw']}, each heading exactly "### W1. Title". Each makes a relationship manipulable. Build spec for a small coding model working alone: purpose, the exact list of controls, exact formulas, what is drawn, initial state, what to notice, numeric acceptance cases, size (720px wide, at most 360px tall), no libraries.
## 4. Guardrails — qualifications the writer must respect. Keep the whole storyboard under ~2,600 words (it must hold the spine, every section, and the full widget specs).''')
        o = chat('gpt', s.web / 'story_p.md', s.web / 'story.md', f'[{s.id}] web storyboard', editable=True)
        wc = len(o.split()); print(f'storyboard: {wc} words, {len(o)} chars')
        if wc > 2800: print(f'  warning: storyboard is over the ~2,600-word target; it is sent inside every webtext prompt (limit {MAX_PROMPT} chars) — trim it if a section prompt errors')
        print(*[l for l in o.split('\n') if re.match(r'#{2,3} ', l)], sep='\n')

    def _story(s):  # GPT sometimes uses # for the four parts
        return parse_story(s.web / 'story.md')

    def webtext(s):
        c = s.c; spine, S, W, g = s._story()
        h = rd(R / 'templates' / 'web_header.md').replace('%%CDESC%%', c['cdesc']).replace('%%TOPIC%%', c['topic'])
        h += '- Code and bit strings go in <code>...</code> (escape &amp; &lt; &gt;), never in TeX. Inside TeX write \\lt and \\gt instead of < and >.\n- The widget lead-in sentence may mention only controls listed in the widget spec below.\n- Tables: plain <table><thead>/<tbody>, at most 4 short columns.\n'
        for x in S:
            k = x[5]; sp = '\n'.join(W[w][:2600] for w in dict.fromkeys(re.findall(r'\bW\d\b', x)) if w in W)
            wr(s.web / f'gem/S{k}.md', f'{h}\n=== NARRATIVE SPINE ===\n{spine}\n=== THIS SECTION ===\n{x}\n=== WIDGET HOSTED (reference; do not describe its internals) ===\n{sp}\n=== GUARDRAILS ===\n{g[:3500]}\n\nWrite the section now.')
            chat('gemini', s.web / f'gem/S{k}.md', s.web / f'gem/S{k}.out.md', editable=True)

    def widgets(s):
        _, _, W, g = s._story(); t = rd(R / 'templates' / 'widget_prompt.txt').replace('%%COURSE%%', s.c['course'])
        wm = os.environ.get('WIDGET_MODEL', 'ds')  # DeepSeek-Flash by default (reliable, passed audits/QA); WIDGET_MODEL=glm tries GLM-5.3-Flash first and falls back to ds after WIDGET_TIMEOUT
        wto = int(os.environ.get('WIDGET_TIMEOUT', '900')) * 1000
        def one(w):
            k = w[1]; wr(s.web / f'widgets/W{k}.spec.md', W[w] + '\n\n' + g)
            wr(s.web / f'widgets/p{k}.txt', t.replace('W4', 'W' + k).replace('#w4', '#w' + k).replace('id="w4"', f'id="w{k}"') + 'Keep visible text minimal: labels, values, at most one short instruction line. No label may overlap another label or a line at 720px or 343px. Check every numeric acceptance case in the spec.\n')
            pf, lg = s.web / f'widgets/p{k}.txt', s.web / f'widgets/log{k}.txt'
            inputs = [f'widgets/W{k}.spec.md']
            outputs = [f'widgets/W{k}.html', f'widgets/W{k}.png']
            generate_assets(wm, pf, s.web, lg, inputs, outputs, wto if wm == 'glm' else None)
            return k, rd(lg)[-500:]
        with ThreadPoolExecutor(3) as ex:
            for k, l in ex.map(one, W): print('== W', k, l)

    def build(s):
        c = s.c; _, sections, widgets, _ = s._story(); n = len(sections)
        b = rd(R / 'templates' / 'build.py').replace('%%TITLE%%', f"{c['course']} Final Review — {c['name']}").replace('%%SUBTITLE%%', c['sub']).replace('%%NSEC%%', str(n))
        wr(s.web / 'build.py', b.replace('%%WIDGETS%%', repr(list(widgets))))
        with TemporaryDirectory(dir=s.web) as tmp:
            page = Path(tmp) / 'page.html'
            r = subprocess.run([sys.executable, 'build.py', str(page)], cwd=s.web, capture_output=True, text=True, encoding='utf8')
            if r.returncode or not page.is_file() or not rd(page).strip():
                raise RuntimeError('Page build failed or produced no HTML: ' + (r.stderr or r.stdout)[-600:])
            page.replace(s.web / 'page.html')
            print(r.stdout[-300:])

    def webaudit(s):
        c = s.c; S = s._story()[1]
        t = '\n'.join(block(rd(s.web / f'gem/S{x[5]}.out.md'), 'html') for x in S)
        wt = widget_text(s.web / 'widgets')
        if wt: t += '\n\n=== WIDGETS (each: rendered visible text at load, control inventory, then its SPEC with numeric acceptance cases; JS source not shown) ===' + wt
        chunks = split_chunks(t, 15600)
        res = []
        for k, ch in enumerate(chunks):
            pf = s.web / f'audit_p{k+1}.md'; of = s.web / f'audit{k+1}.md'
            wr(pf, f"""This is part {k+1} of {len(chunks)} of the HTML text of a {c['cdesc']} final-review web page on {c['topic']} (article sections, and at the end the interactive widgets with their specs). Audit every formula, derivation, sign, numeric example, claim and check-yourself answer; for a widget audit the labels, displayed numbers, initial state and controls against its spec and numeric acceptance cases. "### A1. S3 — title" or "### A1. W1 — title" under "## A. Definitely wrong"; "### B1. ..." under "## B. Imprecise, worth fixing" (only what could mislead on an exam). For each: Source: exact substring, verbatim, ONE line, in backticks; Why; Corrected. Other parts are not shown, so do not report missing cross-references. If nothing is wrong in this part, say NO ERRORS. Plain Markdown only, no cards/SVG/JSX. End with counts.

=== PART {k+1}/{len(chunks)} ===
{ch}""")
            res.append(chat('gpt', pf, of, f'[{s.id}] web audit {k+1}'))
        wr(s.web / 'audit.md', '\n\n'.join(res))
        print(*res, sep='\n--- part ---\n')

    def webfix(s):
        wfiles = active_widgets(s.web / 'widgets')
        s._fix(s.web / 'audit.md', str(s.web / 'gem/fix'), [s.web / f'gem/S{x[5]}.out.md' for x in s._story()[1]] + wfiles, 'HTML with TeX math', f"a {s.c['course']} web review page"); s.build()


if __name__ == '__main__':
    p = Pipe(sys.argv[1])
    for st in sys.argv[2:]:
        print(f'##### {p.id} {st} {time.strftime("%H:%M:%S")}'); getattr(p, st)()
