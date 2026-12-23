#!/usr/bin/env python3
"""Extract text from every PDF under a directory, with page markers.

Usage: python extract_pdf.py <src_dir> <out_dir> [--report]
Output: <out_dir>/<relative path with / -> __>.txt
Each file starts with "===== page N =====" markers so notes can cite [file p.N].
"""
import os
import sys


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if len(args) < 2:
        print('usage: python extract_pdf.py <src_dir> <out_dir>'); return 2
    src, out = args[0], args[1]
    try:
        import fitz  # PyMuPDF
    except ImportError:
        print('PyMuPDF (fitz) is required: pip install pymupdf'); return 2
    os.makedirs(out, exist_ok=True)
    n_pdf = 0
    low = []
    for root, _, files in os.walk(src):
        for fn in sorted(files):
            if not fn.lower().endswith('.pdf'):
                continue
            p = os.path.join(root, fn)
            rel = os.path.relpath(p, src).replace(os.sep, '/').replace('/', '__')[:-4] + '.txt'
            try:
                doc = fitz.open(p)
            except Exception as e:  # noqa: BLE001
                print('SKIP', p, e); continue
            chunks = []
            for i, page in enumerate(doc):
                chunks.append(f'===== page {i + 1} =====\n' + page.get_text())
            text = '\n\n'.join(chunks)
            with open(os.path.join(out, rel), 'w', encoding='utf8') as f:
                f.write(text)
            n_pdf += 1
            if len(text.strip()) < 300:
                low.append((rel, len(text.strip())))
    print(f'extracted {n_pdf} PDFs -> {out}')
    if low:
        print('low-text files (probably scanned; may need OCR or skip):')
        for rel, n in low[:20]:
            print(f'  {rel} ({n} chars)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
