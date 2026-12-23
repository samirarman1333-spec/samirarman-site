import io, os, re

def norm(s):
    return re.sub(r'\s+', ' ', s).strip().lower()

rows = []
for f in sorted(os.listdir('/tmp/mql5/live')):
    slug = f[:-4]
    live = norm(io.open('/tmp/mql5/live/' + f, encoding='utf-8').read())
    src = '/tmp/mql5/tail/%s.txt' % slug
    if not os.path.exists(src):
        src = '/tmp/mql5/txt/%s.txt' % slug
    fetched = norm(io.open(src, encoding='utf-8').read())
    # take the first 3 sentences of the fetched overview
    m = re.search(r'overview(.{200,1200})', fetched)
    frag = m.group(1)[:300] if m else fetched[:300]
    hit = frag[:120] in live
    rows.append((slug, 'same' if hit else 'DIFFERENT'))

diff = [r[0] for r in rows if r[1] == 'DIFFERENT']
print('products:', len(rows))
print('fetched copy differs from the live page:', len(diff))
for s in diff:
    print(' -', s)
