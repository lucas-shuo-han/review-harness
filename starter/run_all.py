"""Closed-loop runner for one session config: produce -> audit -> fix -> verify (auto-retry) -> deploy -> browser QA.

Usage:
  python run_all.py <ID> [all|pdf|web] [--max-rounds N] [--no-deploy]

  pdf : pipe stages (outline sections figs assemble audit fix) -> verify.py pdf
        -> if the gate fails, feed the verify findings to Gemini fix pairs, recompile, re-verify
           (at most --max-rounds extra rounds, default 2)
  web : pipe stages (story webtext widgets build webaudit webfix)
        -> verify.py web (same auto-fix loop)
        -> deploy_build.py -> check_page.cjs (real-browser QA)
  --no-deploy : skip deploy_build.py and check_page.cjs

Finished outputs are reused (pipe.chat), so rerunning the same command resumes where it stopped.
Exit code 0 only when every gate passed (GATE PASS, and QA PASS when deployed).
"""
import re
import subprocess
import sys
import time

import pipe

R = pipe.R
V = R / 'work' / 'verify'
PY = sys.executable


def say(*a):
    print(f'[{time.strftime("%H:%M:%S")}]', *a, flush=True)


def sh(cmd, cwd=R):
    r = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, encoding='utf8', errors='replace')
    return r.returncode, (r.stdout or '') + (r.stderr or '')


def verify_key(p, kind):
    return f'{p.id}-{"PDF" if kind == "pdf" else "WEB"}'


def verify_cmd(p, kind, topic):
    key = verify_key(p, kind)
    if kind == 'pdf':
        return [PY, 'verify.py', 'pdf', key, f'work/{p.id}/tex/{p.c["tex"]}.tex', '--figs', f'work/{p.id}/tex/figs', '--topic', topic]
    return [PY, 'verify.py', 'web', key, p.id, str(len(p._story()[1])), '--topic', topic]


def failed_chunks(key):
    out = []
    for f in sorted(V.glob(f'{key}.*.audit.md')):
        try: t = pipe.rd(f)
        except OSError: continue
        if 'NO ERRORS' not in t: out.append((f, t))
    return out


def apply_fixes(p, kind, key, findings, rnd):
    if kind == 'pdf':
        pre = str(p.W / f'gem/vfix{rnd}_')
        files = [p.W / f'tex/{p.c["tex"]}.tex']
        what, lang = f'a {p.c["course"]} LaTeX review sheet', 'LaTeX'
    else:
        wfiles = sorted((q for q in (p.web / 'widgets').glob('W*.html') if re.fullmatch(r'W\d+\.html', q.name)), key=lambda q: int(re.sub(r'\D', '', q.stem) or 0))
        pre = str(p.web / f'gem/vfix{rnd}_')
        files = [p.web / f'gem/S{x[5]}.out.md' for x in p._story()[1]] + wfiles
        what, lang = f'a {p.c["course"]} web review page', 'HTML with TeX math'
    af = V / f'{key}.round{rnd}.findings.md'
    pipe.wr(af, '\n\n'.join(findings))
    p._fix(af, pre, files, lang, what)
    (p.tex() if kind == 'pdf' else p.build())


def verify_loop(p, kind, topic, max_rounds):
    key = verify_key(p, kind)
    for rnd in range(max_rounds + 1):
        rc, out = sh(verify_cmd(p, kind, topic))
        say(f'verify {kind} round {rnd}: rc={rc}')
        print(out[-1400:])
        if rc == 0 and 'GATE PASS' in out:
            return True
        bad = failed_chunks(key)
        if not bad:
            say('verify failed but no failing chunk file was found — see output above'); return False
        if rnd == max_rounds:
            say('max rounds reached; chunks still failing:', [f.name for f, _ in bad]); return False
        items = []
        for _, t in bad:
            for b in pipe.parts(t, r'### [AB]\d+[.:]'):
                items.append(re.split(r'^## ', b, flags=re.M)[0])
        if not items:
            say('verify flagged', [f.name for f, _ in bad], 'without structured findings (refusal or format problem): inspect, delete those chunk files and rerun')
            return False
        say(f'auto-fix round {rnd}: {len(items)} finding(s) from {[f.name for f, _ in bad]}')
        apply_fixes(p, kind, key, items, rnd)
        for f, _ in bad:  # stale failing chunk outputs must go, otherwise pipe.chat reuses them
            for x in (f, f.with_suffix('.raw'), f.with_suffix('.log')):
                try: x.unlink()
                except OSError: pass
    return False


def deploy_and_qa(p):
    d = p.c.get('deploy')
    if not d:
        say('no "deploy" block in config — skipping deploy / browser QA'); return True
    rc, out = sh([PY, 'deploy_build.py'])
    print(out[-800:])
    if rc != 0:
        say('deploy_build.py failed'); return False
    page = f"deploy/{d['course']}/{d['slug']}.html"
    pdf = f"deploy/{d['course']}/{d['course']}-{d['slug']}.pdf"
    rc, out = sh(['node', 'check_page.cjs', page, '--pdf', pdf, '--shots', f"shots/{d['slug']}", '--json', f'work/{p.id}/qa.json'])
    say('check_page.cjs rc', rc)
    print(out[-1200:])
    return rc == 0


def main(argv):
    if not argv or argv[0] in ('-h', '--help'):
        print(__doc__); return 2
    pid = argv[0]; rest = argv[1:]
    what = 'all'
    if rest and not rest[0].startswith('-'): what = rest.pop(0)
    if what not in ('all', 'pdf', 'web'):
        print('mode must be all, pdf or web'); return 2
    max_rounds = 2
    if '--max-rounds' in rest: max_rounds = int(rest[rest.index('--max-rounds') + 1])
    no_deploy = '--no-deploy' in rest
    if pid not in pipe.CFG:
        print('unknown id', pid, '— known:', ', '.join(pipe.CFG) or '(none)'); return 2
    p = pipe.Pipe(pid); topic = p.c.get('topic', ''); t0 = time.time()
    try:
        if what in ('pdf', 'all'):
            for st in ('outline', 'sections', 'figs', 'assemble', 'audit', 'fix'):
                say('stage', st); getattr(p, st)()
            if not verify_loop(p, 'pdf', topic, max_rounds):
                say('PDF GATE FAILED'); return 1
            say('PDF gate passed')
        if what in ('web', 'all'):
            for st in ('story', 'webtext', 'widgets', 'build', 'webaudit', 'webfix'):
                say('stage', st); getattr(p, st)()
            if not verify_loop(p, 'web', topic, max_rounds):
                say('WEB GATE FAILED'); return 1
            say('WEB gate passed')
            if not no_deploy and not deploy_and_qa(p):
                say('DEPLOY / QA FAILED'); return 1
    except RuntimeError as e:
        say('STOPPED:', e); return 1
    say(f'DONE {pid} ({what}) in {int(time.time() - t0)}s')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
