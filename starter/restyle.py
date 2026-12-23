"""UI-only conversion of a study page to the CS70 hub look: beats, one-by-one reveal, question before answer. No wording changes."""
import re, html
from bs4 import BeautifulSoup, NavigableString, Tag, Comment
import pipe, vcode
R = pipe.R

def recolor(t):
    t = re.sub(r'#1f4e79', '#a86f1a', t, flags=re.I)
    t = re.sub(r'31,\s*78,\s*121', '168,111,26', t)
    return t.replace('c(31)+","+c(78)+","+c(121)', 'c(168)+","+c(111)+","+c(26)')

def cut_widgets(t):
    """replace each outer widget div by a token; returns text, list"""
    ws = []; pos = 0
    while True:
        m = re.compile(r'<div class="widget" data-widget="[^"]*">').search(t, pos)
        if not m: return t, ws
        d = 0
        masked = re.sub(r'<(script|style)\b.*?</\1>', lambda k: ' ' * len(k[0]), t[m.start():], flags=re.S)
        for k in re.finditer(r'<div\b|</div>', masked):
            d += 1 if k[0] == '<div' else -1
            if d == 0: end = m.start() + k.end(); break
        ws.append(t[m.start():end]); tok = f'<wtoken n="{len(ws)-1}"></wtoken>'
        t = t[:m.start()] + tok + t[end:]; pos = m.start() + len(tok)

def words(s): return len(re.findall(r'\w+', s))

def convert(t):
    head, body = t.split('<body>', 1)
    mj = re.search(r'<script>\s*window\.MathJax.*?</script>', head, re.S)[0]
    src = re.search(r'<script src="[^"]*mathjax[^"]*"[^>]*></script>', head)[0]
    title = re.search(r'<title>.*?</title>', head, re.S)[0]
    body = body.split('</main>')[0].split('<main>', 1)[1]
    body, ws = cut_widgets(body)
    body, nv = vcode.apply(body)
    if nv: print('   vertical code blocks:', nv)
    S = BeautifulSoup(body, 'html.parser')
    out = lambda n: n.decode(formatter='minimal') if isinstance(n, Tag) else html.escape(str(n), quote=False)
    inner = lambda n: n.decode_contents(formatter='minimal')
    h1 = inner(S.h1); a, _, b = h1.partition(' — ')
    qn = [0]
    def blocks(sec):
        bl = []
        for n in sec.children:
            if isinstance(n, Comment): continue
            if isinstance(n, NavigableString):
                for part in re.split(r'(\$\$.*?\$\$)', str(n), flags=re.S):
                    if not part.strip(): continue
                    if part.startswith('$$'): bl.append(('dm', f'<div class="dm in-el">{html.escape(part.strip(), quote=False)}</div>', 30, part))
                    else: bl.append(('p', f'<p class="in-el">{html.escape(part.strip(), quote=False)}</p>', words(part), part))
                continue
            tx = n.get_text(' ').strip(); k = n.name; w = words(tx)
            if k == 'h2': bl.append(('h2', f'<h2 class="in-el">{inner(n)}</h2>', 0, tx))
            elif k == 'h3': bl.append(('h3', f'<h3 class="in-el">{inner(n)}</h3>', 0, tx))
            elif k == 'wtoken': bl.append(('w', f'<div class="wbox in-el">{ws[int(n["n"])]}</div>', 0, ''))
            elif k in ('ul', 'ol'):
                for li in n.find_all('li', recursive=False): li['class'] = 'in-el'
                bl.append(('list', out(n), w, tx))
            elif k == 'div' and 'cases' in (n.get('class') or []):
                for c in n.find_all('div', class_='case', recursive=False):
                    for q in c.find_all('p', recursive=False): q['class'] = ['casep', 'in-el']
                    bl.append(('case', f'<div class="case">{inner(c)}</div>', 60, ''))
            elif k == 'div' and 'asm' in (n.get('class') or []): bl.append(('pre', out(n), 40, tx))
            elif k == 'table': bl.append(('tbl', f'<div class="tbl in-el">{out(n)}</div>', 40, tx))
            elif k == 'details':
                qn[0] += 1; s = n.summary.extract(); rest = []
                for c in n.children:
                    if isinstance(c, NavigableString):
                        if str(c).strip(): rest.append(f'<div class="in-el">{html.escape(str(c).strip(), quote=False)}</div>')
                    elif c.name in ('ul', 'ol'):
                        for li in c.find_all('li', recursive=False): li['class'] = 'in-el'
                        rest.append(out(c))
                    elif c.name in ('strong','em','code','span','b','i','br','sub','sup'): rest.append(('inl', out(c)))
                    elif 'asm' in (c.get('class') or []) or 'in-el' in (c.get('class') or []): rest.append(out(c))
                    else: c['class'] = (c.get('class') or []) + ['in-el']; rest.append(out(c))
                if any(isinstance(r, tuple) for r in rest): rest = [f'<div class="in-el">{inner(n).strip()}</div>']   # bare inline answer: keep whole
                bl.append(('q', f'<div class="prompt in-el" id="q{qn[0]}">{inner(s)}</div>\n<div class="ans" data-q="q{qn[0]}">' + '\n'.join(rest) + '</div>', 0, ''))
            else:
                if 'in-el' not in (n.get('class') or []): n['class'] = (n.get('class') or []) + ['in-el']
                bl.append(({'aside': 'aside', 'pre': 'pre', 'p': 'p'}.get(k, 'x'), out(n), 40 if k == 'pre' else w, tx))
        return bl
    def beats(bl):
        g = [[]]; wt = 0
        for i, x in enumerate(bl):
            k = x[0]; pv = bl[i-1] if i else None
            new = False
            if k == 'h3' and any(y[0] != 'h2' for y in g[-1]): new = True
            elif k == 'q': new = True
            elif k == 'case' and pv and pv[0] == 'case' and ('asm' in x[1]): new = True
            elif pv and pv[0] == 'case' and k != 'case': new = True
            elif pv and pv[0] in ('w', 'q'): new = True
            elif k == 'p' and i + 1 < len(bl) and bl[i+1][0] == 'w' and g[-1] and g[-1][-1][0] not in ('h2','h3'): new = True
            elif k == 'w' and pv[0] != 'p': new = True
            elif k in ('p', 'aside') and pv and pv[0] not in ('h2','h3') and wt + x[2] > 125 and (re.match(r'[\W_]*[A-Z0-9$]', x[3])) and not pv[3].rstrip().endswith((':', ',')) and not (pv[0] == 'dm' and not pv[3].rstrip('$ \n}').endswith('.')): new = True
            if new and g[-1]: g.append([]); wt = 0
            g[-1].append(x); wt += x[2]
        return g
    secs = S.find_all('section'); parts = []
    toc = ''.join(f'<li><a href="#{s["id"]}">{inner(s.h2)}</a></li>' for s in secs)
    sub = S.find('p', class_='subtitle'); dl = S.find('p', class_='dl')
    parts.append(f'<section class="beat intro"><div class="stage">\n<p class="eyebrow in-el">{a}</p>\n<h1 class="in-el">{b}</h1>\n'
                 + (f'<p class="subtitle in-el">{inner(sub)}</p>\n' if sub else '') + (f'<p class="dl in-el">{inner(dl)}</p>\n' if dl else '') + f'<ul class="toc in-el">{toc}</ul>\n</div></section>')
    for s in secs:
        for j, g in enumerate(beats(blocks(s))):
            parts.append(f'<section class="beat{" pstart" if j == 0 else ""}"' + (f' id="{s["id"]}"' if j == 0 else '') + '><div class="stage">\n' + '\n'.join(x[1] for x in g) + '\n</div></section>')
    # anything outside sections must not be lost
    extra = [c for c in S.children if isinstance(c, Tag) and c.name not in ('section','h1') and 'subtitle' not in c.get('class', []) and 'dl' not in c.get('class', [])]
    if extra: print('   OUTSIDE SECTIONS:', [str(c)[:120] for c in extra])
    page = f'<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<link rel="icon" href="data:,">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n{title}\n{mj}\n{src}\n<style>\n{pipe.rd(R/"hub.css")}</style>\n</head>\n<body>\n<main>\n' + '\n'.join(parts) + f'\n<div class="tail"></div>\n</main>\n<script>\n{pipe.rd(R/"hub.js")}</script>\n</body>\n</html>\n'
    page = page.replace('<strong>Pitfall.</strong>', '<strong>Pitfall</strong>')
    page = recolor(page)
    return page

def text_of(t):
    t = t.split('<main>', 1)[1].split('</main>')[0]
    t = re.sub(r'<ul class="toc.*?</ul>', '', t, flags=re.S)
    t = recolor(t)
    t = t.replace('<strong>Pitfall.</strong>', '<strong>Pitfall</strong>')
    s = BeautifulSoup(t, 'html.parser')
    return re.sub(r'[\s;:.,—]+|\band\b', '', ''.join(str(x) for x in s.find_all(string=True)))
