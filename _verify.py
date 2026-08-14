#!/usr/bin/env python3
"""Final verification of the gallery of 100. Prints a report and exits non-zero on problems."""
import hashlib, html.parser, os, re, sys

ROOT = os.path.dirname(os.path.abspath(__file__))

class P(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.err = None
    def error(self, message):
        self.err = message

def check_html(path, report):
    size = os.path.getsize(path)
    with open(path, 'r', encoding='utf-8', errors='replace') as f:
        src = f.read()
    if size < 3000:
        report.append(f"  SMALL ({size}B): {os.path.basename(path)}")
    if not re.search(r'<!doctype\s+html', src, re.I):
        report.append(f"  NO DOCTYPE: {os.path.basename(path)}")
    for pat in [r'https?://', r'@import', r'//cdn', r'<script[^>]+src=', r'<link[^>]+href=[^#]']:
        m = re.search(pat, src)
        if m:
            report.append(f"  EXTERNAL REF ({pat!r}): {os.path.basename(path)} :: {src[max(0,m.start()-40):m.start()+40]!r}")
    parser = P()
    try:
        parser.feed(src); parser.close()
    except Exception as e:
        report.append(f"  PARSE FAIL: {os.path.basename(path)} :: {e}")
    else:
        if parser.err:
            report.append(f"  PARSE ERR: {os.path.basename(path)} :: {parser.err}")
    return hashlib.md5(src.encode('utf-8', 'replace')).hexdigest()

def check_txt(path, report):
    with open(path, 'r', encoding='utf-8', errors='replace') as f:
        t = f.read()
    if len(t.strip()) < 300:
        report.append(f"  THIN TXT ({len(t.strip())} chars): {os.path.basename(path)}")
    low = t.lower()
    for kw in ['title', 'prompt', 'description', 'techniques', 'interaction']:
        if kw not in low:
            report.append(f"  TXT MISSING '{kw}': {os.path.basename(path)}")

def main():
    report = []
    htmls, txts, bases = {}, {}, []
    for fn in sorted(os.listdir(ROOT)):
        if fn.startswith('_') or fn.startswith('.'):
            continue
        if fn.endswith('.html'):
            htmls[fn[:-5]] = fn
        elif fn.endswith('.txt'):
            txts[fn[:-4]] = fn
    print(f"html files on disk: {len(htmls)}   txt files on disk: {len(txts)}")
    # expected 001..100 (any slug suffix)
    prefixes = set()
    for b in htmls: prefixes.add(b[:3])
    for b in txts: prefixes.add(b[:3])
    missing = []
    for i in range(1, 101):
        n = f"{i:03d}"
        if n not in prefixes: missing.append(n)
    if missing:
        print("MISSING:"); [print("  " + m) for m in missing]
    # every base pair
    for b in sorted(htmls):
        if b not in txts:
            report.append(f"  NO TXT MATCH: {b}.html")
    for b in sorted(txts):
        if b not in htmls:
            report.append(f"  NO HTML MATCH: {b}.txt")
    if report: print("PAIRING/STRUCTURE PROBLEMS:")
    for r in report: print(r)
    # deep checks
    report2 = []
    hashes = {}
    for b, fn in sorted(htmls.items()):
        h = check_html(os.path.join(ROOT, fn), report2)
        hashes.setdefault(h, []).append(fn)
    for b, fn in sorted(txts.items()):
        check_txt(os.path.join(ROOT, fn), report2)
    if report2:
        print("PER-FILE PROBLEMS:")
        for r in report2: print(r)
    dups = {h: v for h, v in hashes.items() if len(v) > 1}
    if dups:
        print("IDENTICAL FILES (bad):")
        for v in dups.values(): print("  " + ", ".join(v))
    else:
        print("No two HTML files are byte-identical.")
    total = len(htmls) + len(txts)
    print(f"TOTAL FILES: {total}  ({len(htmls)} html + {len(txts)} txt)")
    ok = (len(htmls) == 100 and len(txts) == 100 and not missing and not report and not report2 and not dups)
    print("RESULT:", "PASS" if ok else "PROBLEMS FOUND")
    sys.exit(0 if ok else 1)

if __name__ == '__main__':
    main()
