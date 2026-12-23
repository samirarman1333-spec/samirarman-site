import io, os, re, sys

def excerpt(slug, limit=1600):
    p = '/tmp/mql5/txt/%s.txt' % slug
    if not os.path.exists(p):
        return '(no listing stored)'
    t = io.open(p, encoding='utf-8').read()
    # start after the first "Overview" or after the product title block
    m = re.search(r'\n#+\s*Overview\s*\n', t)
    start = m.end() if m else 0
    body = t[start:]
    body = re.sub(r'\n{2,}', '\n', body)
    return body[:limit]

for slug in sys.argv[1:]:
    print('=' * 68)
    print(slug)
    print(excerpt(slug))
