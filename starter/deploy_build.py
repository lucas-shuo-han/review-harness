"""Assemble deploy/ from configs/*.json entries that have a "deploy" block.

python deploy_build.py

A session config in configs/<ID>.json can add:
  "deploy": {"course": "cs170", "slug": "graphs", "title": "Graphs",
             "page": "work/CS170-GRAPH/web/page.html",
             "pdf":  "work/CS170-GRAPH/tex/S02.pdf"}

Optional extra files per course: configs/_deploy_extras.json
  {"cs170": [{"src": "assets/practice.html", "file": "practice.html", "title": "Past Exam Practice"}]}
"""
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


def main():
    entries = []
    for cfgp in sorted((R / 'configs').glob('*.json')):
        try:
            c = json.loads(cfgp.read_text(encoding='utf8'))
        except Exception as e:  # noqa: BLE001
            print('config error', cfgp.name, e); continue
        if isinstance(c, dict) and c.get('deploy'):
            entries.append(c)
    extras = {}
    ex = R / 'configs' / '_deploy_extras.json'
    if ex.exists():
        try:
            extras = json.loads(ex.read_text(encoding='utf8'))
        except Exception as e:  # noqa: BLE001
            print('extras error', e)
    courses = {}
    for c in entries:
        courses.setdefault(c['deploy']['course'], []).append((c, c['deploy']))
    for course, items_cfg in sorted(courses.items()):
        ddir = D / course
        ddir.mkdir(parents=True, exist_ok=True)
        pipe.wr(ddir / '.htaccess', 'Require all granted\n')
        items = ''
        for c, dd in items_cfg:
            pg = R / dd['page']
            pdfp = R / dd['pdf']
            if not pg.exists() or not pdfp.exists():
                print('SKIP', c.get('id'), 'missing', dd['page'] if not pg.exists() else dd['pdf'])
                continue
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
            old = restyle.text_of(t)
            t = restyle.convert(t)
            same = old == restyle.text_of(t)
            print(dd['slug'], 'TEXT SAME' if same else 'TEXT DIFFERS', 'beats', t.count('class="beat'), 'link', n, 'leftover', left[:3], len(t))
            pipe.wr(ddir / f"{dd['slug']}.html", t)
            shutil.copy(pdfp, ddir / fn)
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
    main()
