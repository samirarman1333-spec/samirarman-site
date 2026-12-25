import io, json, os, sys

# Old build URLs that people hold: the 35 product pages as .html files plus the
# old catalogue index. Each one becomes a small page that sends the visitor to
# the same product on the new build, and tells a search engine the new address
# is the real one.
# Only the old product addresses. The old home page and the old catalogue were
# /index.html and /ea/, and both of those paths belong to the new build already:
# writing a redirect over them would replace the new home page and the new
# catalogue with a redirect to themselves.
OLD = ['ea/%s.html' % e['slug'] for e in
       json.load(io.open('data/eas.json', encoding='utf-8'))]

SITE = sys.argv[1].rstrip('/') if len(sys.argv) > 1 else 'https://samirarman1333-spec.github.io/samirarman-site'
DIST = sys.argv[2] if len(sys.argv) > 2 else 'docs'

TPL = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>This page has moved</title>
<link rel="canonical" href="{new}">
<meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url={new}">
<script>location.replace("{new}");</script>
</head>
<body>
<p>This page has moved to <a href="{new}">{new}</a>.</p>
</body>
</html>
"""


def target(path):
    # ea/x.html -> /ea/x/ ; ea/ -> /ea/ ; index.html and '' -> /
    if path in ('', 'index.html'):
        return SITE + '/'
    if path.endswith('/index.html'):
        return SITE + '/' + path[:-len('index.html')]
    if path.endswith('.html'):
        return SITE + '/' + path[:-5] + '/'
    return SITE + '/' + path


n = 0
for path in OLD:
    full = os.path.join(DIST, path)
    if os.path.exists(full):
        # a real page lives at this path in the new build: never overwrite it
        print('  kept the built page at', path)
        continue
    os.makedirs(os.path.dirname(full) or '.', exist_ok=True)
    with io.open(full, 'w', encoding='utf-8') as fh:
        fh.write(TPL.format(new=target(path)))
    n += 1
print('wrote', n, 'redirect pages into', DIST)
