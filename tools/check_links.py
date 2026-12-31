#!/usr/bin/env python3
"""Checks every relative link and anchor of the built site. Run: python3 tools/check_links.py"""
import pathlib, re, sys
S = pathlib.Path(__file__).resolve().parent.parent / 'site'
ids, n, bad, out = {}, 0, [], []
for f in S.rglob('*.html'): ids[f.resolve()] = set(re.findall(r'\bid="([^"]+)"', f.read_text()))
for f in list(ids):
    for u in re.findall(r'(?:href|src)="([^"]+)"', f.read_text()):
        n += 1
        if re.match(r'https://', u) or re.match(r'\.\./\.\./(mixing|arrangement|sounddesign)/[\w./-]+\.html$', u): out.append(u); continue
        p, _, a = u.partition('#')
        g = (f.parent / p).resolve() if p else f
        if re.match(r'[a-z]+:', u) or not g.is_file() or (a and a not in ids.get(g, ())): bad.append((str(f.relative_to(S)), u))
print(n, 'links,', len(bad), 'broken,', len(out), 'lead out of the site (not checked)'); [print(*b) for b in bad[:40]]
sys.exit(bool(bad))
