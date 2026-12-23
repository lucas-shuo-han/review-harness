"""Second-pass independent audit (NO ERRORS gate).

Usage:
  python verify.py pdf <key> <tex-rel-path> [--figs <rel-figs-dir>] --topic "<description>"
  python verify.py web <key> <work-id> <n_sections> --topic "<description>"

Examples:
  python verify.py pdf B04 work/61B-S04/tex/S04.tex --figs work/61B-S04/tex/figs --topic "CS61B graphs"
  python verify.py web B04 61B-S04 7 --topic "CS61B graphs"

Env:
  SITE=gemini     (default; chunks are kept <=15.6K chars so the full prompt stays under MAX_PROMPT 17.5K / the ~20K input limit)
  TAG=<suffix>    (optional output suffix)
  ALLOW_GPT=1     (only if ChatGPT is available: allow SITE=gpt; default 0 = Gemini only)

Output:
  work/verify/<key>.<i>[TAG].md / .audit.md  and combined work/verify/<key>[TAG].audit.md
  Every chunk must end up saying NO ERRORS for the gate to pass.
"""
import os
import sys

import pipe

V = pipe.R / 'work' / 'verify'

RULE = """Report ONLY statements, formulas, numbers, code, figure or widget content that are actually wrong, or that would lead a student to a wrong exam answer. Re-derive the numeric examples. For a widget, check the labels, displayed numbers, initial state and controls against its spec and numeric acceptance cases. Do not report missing caveats, style, or standard course simplifications. Each as "### A1. item/section — title" with Source: exact substring, verbatim, ONE line, in backticks; Why; Corrected (shortest). If nothing is wrong, answer exactly: NO ERRORS. Plain Markdown only."""


def web(work_id, n):
    t = '\n'.join(pipe.block(pipe.rd(pipe.R / f'work/{work_id}/web/gem/S{k}.out.md'), 'html') for k in range(1, n + 1))
    wdir = pipe.R / f'work/{work_id}/web/widgets'
    wt = pipe.widget_text(wdir) if wdir.exists() else ''
    if wt: t += '\n\n=== WIDGETS (each: rendered visible text at load, control inventory, then its SPEC with numeric acceptance cases; JS source not shown) ===' + wt
    return t


def pdf(rel_tex, rel_figs=None):
    t = pipe.rd(pipe.R / rel_tex)
    if rel_figs:
        t += '\n=== FIGURES ===\n' + '\n'.join('--- ' + p.name + '\n' + pipe.rd(p) for p in sorted((pipe.R / rel_figs).glob('D*.tex')))
    return t


def split(t, n=15600):
    return pipe.split_chunks(t, n)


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
    site = os.environ.get('SITE', 'gemini')
    if site == 'gpt' and os.environ.get('ALLOW_GPT', '0') != '1': site = 'gemini'  # Gemini only unless ALLOW_GPT=1
    tag = os.environ.get('TAG', '')
    if mode == 'pdf':
        text = pdf(rest[0], figs)
        desc = 'sheet (LaTeX source)'
        n_split = 40000 if site == 'gpt' else 15600
    elif mode == 'web':
        work_id, n = rest[0], int(rest[1])
        text = web(work_id, n)
        desc = 'web page (HTML article + interactive widget HTML with specs)'
        n_split = 40000 if site == 'gpt' else 15600
    else:
        print('unknown mode, use pdf or web')
        return 2
    chunks = split(text, n_split)
    res = []
    for i, c in enumerate(chunks):
        out = V / f'{key}.{i}{tag}.audit.md'
        n = len(chunks)
        prompt = (f'Final check of part {i + 1} of {n} of a UC Berkeley final-review {desc} on {topic}. '
                  f'It was already corrected once. Other parts are not shown, so do not report undefined references. {RULE}\n\n=== TEXT ===\n{c}')
        pipe.wr(V / f'{key}.{i}{tag}.md', prompt)
        o = pipe.chat(site, V / f'{key}.{i}{tag}.md', out)
        res.append(f'--- part {i + 1}/{n}\n' + o)
    combined = '\n'.join(res)
    pipe.wr(V / f'{key}{tag}.audit.md', combined)
    print('=====', key)
    print(combined[:9000])
    ok = all(('NO ERRORS' in x) for x in res) and len(res) > 0
    print('GATE', 'PASS' if ok else 'FAIL', f'({len(res)} parts)')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
