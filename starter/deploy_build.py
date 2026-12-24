"""Assemble deploy/ from configs/*.json entries that have a "deploy" block.

python deploy_build.py [--require-id ID]

A session config in configs/<ID>.json can add:
  "deploy": {"course": "cs170", "slug": "graphs", "title": "Graphs",
             "page": "work/CS170-GRAPH/web/page.html",
             "pdf":  "work/CS170-GRAPH/tex/S02.pdf"}

Optional extra files per course: configs/_deploy_extras.json
  {"cs170": [{"src": "assets/practice.html", "file": "practice.html", "title": "Past Exam Practice"}]}
"""
import argparse
import json
import re
import shutil

import pipe
import restyle

R = pipe.R
D = R / 'deploy'

CSS = ("body{max-width:784px;margin:0 auto;padding:16vh 32px;font:20px/1.6 'Times New Roman',Times,serif;"
       "color:#1d1d1b;background:#faf9f6}h1{font:400 46px/1.12 'Times New Roman',Times,serif;margin:0 0 36px}"
       "ul{list-style:none;padding:0;margin:0;border-top:1px solid rgba(0,0,0,.12)}"
       "li{border-bottom:1px solid rgba(0,0,0,.12)}"
       "a{display:block;padding:16px 0;color:inherit;text-decoration:none}a:hover{color:#a86f1a}"
       "@media(max-width:600px){body{padding:64px 20px}h1{font-size:34px}}")


def build(require_id=None, expected=None):
    entries = []
    for cfgp in sorted((R / 'configs').glob('*.json')):
        if cfgp.name == '_deploy_extras.json':
            continue
        try:
            c = json.loads(pipe.rd(cfgp))
        except ValueError as exc:
            raise ValueError(f'invalid config {cfgp.name}: {exc}') from exc
        if isinstance(c, dict) and ('deploy' in c or 'id' in c):
            entries.append(c)
    if require_id is not None:
        matches = [c for c in entries if c.get('id') == require_id]
        if len(matches) != 1 or not matches[0].get('deploy'):
            raise ValueError(f'expected one deploy config for {require_id}')
        if expected is not None and matches[0]['deploy'] != expected:
            raise ValueError(f'deploy config changed for {require_id}')

    ex = R / 'configs' / '_deploy_extras.json'
    extras = json.loads(pipe.rd(ex)) if ex.exists() else {}
    if not isinstance(extras, dict):
        raise ValueError('invalid configs/_deploy_extras.json')
    courses = {}
    outputs = set()
    skipped = set()
    for c in entries:
        if 'deploy' not in c:
            continue
        dd = c['deploy']
        if not isinstance(dd, dict) or not all(isinstance(dd.get(k), str) and dd[k].strip()
                                               for k in ('course', 'slug', 'title', 'page', 'pdf')):
            raise ValueError(f"invalid deploy block for {c.get('id')}")
        course, slug = dd['course'], dd['slug']
        if any(s in ('.', '..') or re.search(r'[/\\:]', s) for s in (course, slug)):
            raise ValueError(f'invalid deploy target {course}/{slug}')
        ddir = D / course
        targets = {ddir / f'{slug}.html', ddir / f'{course}-{slug}.pdf'}
        sources = (R / dd['page'], R / dd['pdf'])
        missing = next((p for p in sources if not p.is_file() or not p.stat().st_size), None)
        if missing:
            if require_id is not None and c.get('id') == require_id:
                raise ValueError(f'{require_id}: missing or empty {missing}')
            print('SKIP', c.get('id'), 'missing or empty', missing)
            skipped.update(targets)
            continue
        if slug.lower() == 'index' or targets & outputs:
            raise ValueError(f'duplicate deploy target {course}/{slug}')
        outputs.update(targets)
        courses.setdefault(course, []).append(dd)
    if require_id is None:
        for path in skipped - outputs:
            if path.exists():
                raise ValueError(f'previous deployment has no current source: {path}')
    for course, items_cfg in sorted(courses.items()):
        ddir = D / course
        for e in extras.get(course, []):
            if (ddir / e['file']).resolve() in outputs:
                raise ValueError(f"extra file conflicts with deploy target: {e['file']}")
        ddir.mkdir(parents=True, exist_ok=True)
        pipe.wr(ddir / '.htaccess', 'Require all granted\n')
        items = ''
        for dd in items_cfg:
            pg = R / dd['page']
            pdfp = R / dd['pdf']
            t = pg.read_text(encoding='utf8')
            t = re.sub(r'Final Review — S0\d ', 'Final Review — ', t)
            fn = f"{course}-{dd['slug']}.pdf"
            link = f'<p class="dl"><a href="{fn}" download>Download PDF</a> · <a href="./">All topics</a></p>'
            t, n = re.subn(r'(<p class="subtitle">.*?</p>)', lambda m: m[1] + '\n' + link, t, count=1, flags=re.S)
            if n == 0:
                t = t.replace('</h1>', '</h1>\n' + link, 1)
                n = 1
            t = t.replace('</head>', '<style>@media(min-width:700px){mjx-container[display="true"]>svg{max-width:100%;height:auto}}</style>\n</head>', 1)
            left = re.findall(r'\bS0\d\b.{0,30}', re.sub(r'<(script|style).*?</\1>', '', t, flags=re.S))
            try:
                old = restyle.text_of(t)
                t = restyle.convert(t)
            except (LookupError, AttributeError, TypeError, ValueError) as exc:
                raise ValueError(f'invalid source page {pg}: {exc}') from exc
            if not t.strip():
                raise ValueError(f'empty page from {pg}')
            same = old == restyle.text_of(t)
            print(dd['slug'], 'TEXT SAME' if same else 'TEXT DIFFERS', 'beats', t.count('class="beat'), 'link', n, 'leftover', left[:3], len(t))
            page = ddir / f"{dd['slug']}.html"
            pipe.wr(page, t)
            shutil.copy(pdfp, ddir / fn)
            if not page.stat().st_size or not (ddir / fn).stat().st_size:
                raise ValueError(f'empty deployment for {page}')
            items += f'<li><a href="{dd["slug"]}.html">{dd["title"].replace("&", "&amp;")}</a></li>\n'
        for e in extras.get(course, []):
            if e.get('src') and (R / e['src']).exists():
                shutil.copy(R / e['src'], ddir / e['file'])
            items += f'<li><a href="{e["file"]}">{e["title"].replace("&", "&amp;")}</a></li>\n'
        title = course.upper() + ' Final Review'
        pipe.wr(ddir / 'index.html',
                f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><link rel="icon" href="data:,"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><style>{CSS}</style></head>\n<body><h1>{title}</h1>\n<ul>\n{items}</ul></body></html>\n')
        print('deployed', course, '->', ddir)
    if not courses:
        print('no deploy blocks found in configs/*.json')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--require-id', help='fail unless this session is built')
    args = parser.parse_args()
    try:
        build(args.require_id)
    except (ValueError, OSError) as exc:
        parser.exit(1, f'deploy failed: {exc}\n')
