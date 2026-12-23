"""Inline code holding two or more statements becomes a vertical block, one statement per line.
Labelled runs (Prologue / Body / Epilogue) become a two-column panel."""
import re, html, itertools
LAB = r'<(em|strong)>(Prologue|Body|Epilogue):</\1>\s*'
INS = r'(?:lui|addi|add|lw|sw|li|mv|jal|jalr|slli|auipc)'

def stmts(x):
    """split at top-level semicolons"""
    out, d, cur = [], 0, ''
    for ch in html.unescape(x):
        if ch in '({': d += 1
        if ch in ')}': d -= 1
        if ch == ';' and d == 0: out.append(cur.strip()); cur = ''
        else: cur += ch
    tail = cur.strip()
    semi = not tail                      # C statement list ends with ';'
    if tail: out.append(tail)
    return [o for o in out if o], semi

def mark(t, store):
    t = re.sub(rf'<code>({INS} [^<;]*)</code>(?:, | and )<code>({INS} [^<;]*)</code>(?=\.?</)', r'<code>\1; \2</code>', t)
    def one(m):
        s, semi = stmts(m[3])
        if len(s) < 2: return m[0]
        c = bool(re.search(r'[={]', m[3]))      # C keeps its semicolons, assembly does not need them
        if not c:                                # line up the operands under the longest mnemonic
            w = max(len(x.split(' ', 1)[0]) for x in s)
            s = [x.split(' ', 1)[0].ljust(w) + ' ' + x.split(' ', 1)[1] if ' ' in x else x for x in s]
        store.append((m[2], '\n'.join(html.escape(x + (';' if c else ''), quote=False) for x in s)))
        return f'\x01{len(store) - 1}\x02'
    return _sub(t, one)

def _sub(t, one):
    pat = re.compile(r'(?:<(?:em|strong)>(Prologue|Body|Epilogue):</(?:em|strong)>\s*)?<code>([^<]*)</code>')
    class M:                              # same indices as one() expects
        def __init__(s, m): s.m = m
        def __getitem__(s, i): return {0: s.m[0], 2: s.m[1], 3: s.m[2]}[i]
    return pat.sub(lambda m: one(M(m)), t)

def panel(items):
    """items: [(label, code)]"""
    out = ''
    for lab, g in itertools.groupby(items, key=lambda x: bool(x[0])):
        if lab: out += '<div class="asm">' + ''.join(f'<div class="ar in-el"><span class="al">{l}</span><pre><code>{c}</code></pre></div>' for l, c in g) + '</div>'
        else: out += ''.join(f'<pre class="in-el"><code>{c}</code></pre>' for _, c in g)
    return out

def split(inner, store):
    """text with markers -> [('t', html) | ('c', html)]"""
    out = []
    for k, x in enumerate(re.split(r'((?:\x01\d+\x02(?:\s|<br\s*/?>|\.(?=\s|$))*)+)', inner)):
        if k % 2:
            out.append(('c', [store[int(n)] for n in re.findall(r'\x01(\d+)\x02', x)]))
        else:
            x = re.sub(r'^(?:\s|<br\s*/?>)*[.,]?\s*|(?:\s|<br\s*/?>)+$', '', x) if k else re.sub(r'(?:\s|<br\s*/?>)+$', '', x)
            if x.strip(): out.append(('t', x))
    for i, (k, x) in enumerate(out[:-1]):
        if k == 't' and out[i + 1][0] == 'c' and not out[i + 1][1][0][0] and not re.search(r'[:,.]$', x): out[i] = ('t', x + ':')
    return [(k, panel(x)) if k == 'c' else (k, x) for k, x in out]

def apply(t):
    pres = []
    t = re.sub(r'<pre\b.*?</pre>', lambda m: (pres.append(m[0]), f'\x03{len(pres) - 1}\x04')[1], t, flags=re.S)
    store = []; t = mark(t, store)
    def p(m):
        if '\x01' not in m[0]: return m[0]
        return ''.join(f'<p>{x}</p>' if k == 't' else x for k, x in split(m[1], store))
    t = re.sub(r'<p>((?:(?!</p>).)*)</p>', p, t, flags=re.S)
    def ul(m):
        if '\x01' not in m[0]: return m[0]
        o = ''
        for li in re.findall(r'<li>(.*?)</li>', m[0], re.S):
            o += '<div class="case">' + ''.join(f'<p>{x}</p>' if k == 't' else x for k, x in split(li, store)) + '</div>'
        return f'<div class="cases">{o}</div>'
    t = re.sub(r'<ul>.*?</ul>', ul, t, flags=re.S)
    def sm(m):
        if '\x01' not in m[0]: return m[0]
        return '<summary>' + ''.join(f'<span class="ql">{x}</span>' if k == 't' else x.replace(' in-el', '').replace('class="in-el"', '') for k, x in split(m[1], store)) + '</summary>'
    t = re.sub(r'<summary>(.*?)</summary>', sm, t, flags=re.S)
    left = re.findall(r'.{40}\x01\d+\x02.{20}', t, re.S)
    if left: print('   VCODE LEFT', left)
    return re.sub(r'\x03(\d+)\x04', lambda m: pres[int(m[1])], t), len(store)
