"""Check that every picture and video on the site is shown in one place only.

Counts what a visitor sees: <img src>, <video src/data-src> and <video poster>, plus CSS url() backgrounds in the
pages' inline styles. data-full (the lightbox copy of the same picture) is not a second use. Each tag's files are
counted once. Also reports files that a page references but that are missing.
Run: python3 tools/check_media.py
"""
import re, os, glob, collections
SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
IGNORE = re.compile(r'(favicon|og\.jpg|\.svg$)')
uses = collections.defaultdict(list); missing = set()
for page in sorted(glob.glob(SITE + '*.html') + glob.glob(SITE + 'projects/*.html')):
    rel = os.path.relpath(page, SITE); html = open(page, encoding='utf-8').read()
    if 'http-equiv="refresh"' in html: continue                       # old URLs that redirect
    for tag in re.findall(r'<(?:img|video|source)\b[^>]*>', html):
        files = set()
        for attr in ('src', 'data-src', 'poster'):
            m = re.search(r'\s' + attr + r'="([^"]+)"', tag)
            if m and not m.group(1).startswith(('http', 'data:')): files.add(m.group(1))
        for f in files:
            path = os.path.normpath(os.path.join(os.path.dirname(page), f.split('?')[0]))
            if IGNORE.search(path): continue
            if not os.path.exists(path): missing.add((rel, f))
            uses[os.path.relpath(path, SITE)].append(rel)
    for f in re.findall(r'url\(["\']?([^)"\']+)', html):
        if f.startswith(('http', 'data:', '#')): continue
        path = os.path.normpath(os.path.join(os.path.dirname(page), f.split('?')[0]))
        if not IGNORE.search(path): uses[os.path.relpath(path, SITE)].append(rel + ' (css)')
dupes = {f: p for f, p in uses.items() if len(p) > 1}
for f, p in sorted(dupes.items()): print('USED %dx  %s  <- %s' % (len(p), f, ', '.join(p)))
for rel, f in sorted(missing): print('MISSING  %s  in %s' % (f, rel))
print('%d files shown, %d shown more than once, %d missing' % (len(uses), len(dupes), len(missing)))
