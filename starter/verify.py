"""Second-pass independent audit (NO ERRORS gate).

Usage:
  python verify.py pdf <key> <tex-rel-path> [--figs <rel-figs-dir>] --topic "<description>"
  python verify.py web <key> <work-id> <n_sections> --topic "<description>"

Examples:
  python verify.py pdf 61B-S04-PDF work/61B-S04/tex/S04.tex --figs work/61B-S04/tex/figs --topic "CS61B graphs"
  python verify.py web 61B-S04-WEB 61B-S04 7 --topic "CS61B graphs"

Env:
  SITE=gemini     (default; chunks are kept <=15.6K chars so the full prompt stays under MAX_PROMPT 17.5K / the ~20K input limit)
  TAG=<suffix>    (optional output suffix)
  ALLOW_GPT=1     (only if ChatGPT is available: allow SITE=gpt; default 0 = Gemini only)

Output:
  work/verify/<key>.<i>[TAG].md / .audit.md  and combined work/verify/<key>[TAG].audit.md
  A .audit.sha256 sidecar binds each reply to its request. Legacy replies are rechecked once.
  Every chunk must say exactly NO ERRORS for the gate to pass.
"""
import hashlib
import json
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import pipe

V = pipe.R / 'work' / 'verify'

RULE = """Report ONLY statements, formulas, numbers, code, figure or widget content that are actually wrong, or that would lead a student to a wrong exam answer. Re-derive the numeric examples. For a widget, check the labels, displayed numbers, initial state and controls against its spec and numeric acceptance cases. Do not report missing caveats, style, or standard course simplifications. Each as "### A1. item/section — title" with Source: exact substring, verbatim, ONE line, in backticks; Why; Corrected (shortest). If nothing is wrong, answer exactly: NO ERRORS. Plain Markdown only."""


def web(work_id, n):
    t = '\n'.join(pipe.block(pipe.rd(pipe.R / f'work/{work_id}/web/gem/S{k}.out.md'), 'html') for k in range(1, n + 1))
    if not t.strip():
        return ''
    wdir = pipe.R / f'work/{work_id}/web/widgets'
    wt = pipe.widget_text(wdir) if wdir.exists() else ''
    if wt: t += '\n\n=== WIDGETS (each: rendered visible text at load, control inventory, then its SPEC with numeric acceptance cases; JS source not shown) ===' + wt
    return t


def pdf(rel_tex, rel_figs=None):
    t = pipe.rd(pipe.R / rel_tex)
    if not t.strip():
        return ''
    if rel_figs:
        t += '\n=== FIGURES ===\n' + '\n'.join('--- ' + p.name + '\n' + pipe.rd(p) for p in sorted((pipe.R / rel_figs).glob('D*.tex')))
    return t


def split(t, n=15600):
    return pipe.split_chunks(t, n)


def passed(reply):
    return reply.strip() == 'NO ERRORS'


def cache_stamp(out):
    return out.with_suffix('.sha256')


def audit_chunk(mode, site, prompt, src, out):
    stamp = cache_stamp(out)

    def digest(reply):
        data = json.dumps([mode, site, prompt, reply]).encode('utf8')
        return hashlib.sha256(data).hexdigest()

    try:
        reply = pipe.rd(out)
        if reply.strip() and pipe.rd(stamp) == digest(reply):
            pipe.wr(src, prompt)
            return reply
    except (FileNotFoundError, UnicodeDecodeError):
        pass

    # pipe.chat reuses any existing output. Stage a fresh request without
    # touching the previous audit until the adapter successfully returns.
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent) as tmp:
        request, result = Path(tmp) / src.name, Path(tmp) / out.name
        pipe.wr(request, prompt)
        try:
            reply = pipe.chat(site, request, result)
        finally:
            for suffix in ('.raw', '.log'):
                artifact = result.with_suffix(suffix)
                if artifact.exists():
                    artifact.replace(out.with_suffix(suffix))
        request.replace(src)
        result.replace(out)
        pipe.wr(stamp, digest(reply))
        return reply


def audit(mode, key, text, topic):
    """Return the gate verdict and this invocation's (path, reply) pairs."""
    site = os.environ.get('SITE', 'gemini')
    if site == 'gpt' and os.environ.get('ALLOW_GPT', '0') != '1': site = 'gemini'  # Gemini only unless ALLOW_GPT=1
    tag = os.environ.get('TAG', '')
    desc = 'sheet (LaTeX source)' if mode == 'pdf' else 'web page (HTML article + interactive widget HTML with specs)'
    chunks = split(text, 40000 if site == 'gpt' else 15600)
    n = len(chunks)
    res = []
    for i, c in enumerate(chunks):
        out = V / f'{key}.{i}{tag}.audit.md'
        prompt = (f'Final check of part {i + 1} of {n} of a UC Berkeley final-review {desc} on {topic}. '
                  f'It was already corrected once. Other parts are not shown, so do not report undefined references. {RULE}\n\n=== TEXT ===\n{c}')
        reply = audit_chunk(mode, site, prompt, V / f'{key}.{i}{tag}.md', out)
        res.append((out, reply))
    combined = '\n'.join(f'--- part {i + 1}/{n}\n{reply}' for i, (_, reply) in enumerate(res))
    pipe.wr(V / f'{key}{tag}.audit.md', combined)
    print('=====', key)
    print(combined[:9000])
    ok = bool(res) and all(passed(reply) for _, reply in res)
    print('GATE', 'PASS' if ok else 'FAIL', f'({len(res)} parts)')
    return ok, res


def main(argv):
    if len(argv) < 4:
        print(__doc__)
        return 2
    mode, key = argv[0], argv[1]
    rest = argv[2:]
    topic = ''
    if '--topic' in rest:
        i = rest.index('--topic')
        topic = rest[i + 1] if i + 1 < len(rest) else ''
        rest = rest[:i] + rest[i + 2:]
    figs = None
    if '--figs' in rest:
        i = rest.index('--figs')
        figs = rest[i + 1]
        rest = rest[:i] + rest[i + 2:]
    if mode == 'pdf':
        text = pdf(rest[0], figs)
    elif mode == 'web':
        text = web(rest[0], int(rest[1]))
    else:
        print('unknown mode, use pdf or web')
        return 2
    ok, _ = audit(mode, key, text, topic)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
