import re, io, collections

h = io.open('docs/ea/index.html', encoding='utf-8').read()
cards = re.findall(r'<a class="card[^"]*"[^>]*>|<article class="card[^"]*"[^>]*>', h)
print('card opens:', len(cards))
# find all blocks with data-family
blocks = re.findall(r'<(?:a|article|li)\b[^>]*data-family="([^"]*)"[^>]*>(.*?)</(?:a|article|li)>', h, re.S)
print('blocks with family:', len(blocks))
rows = []
for fam, body in blocks:
    name = re.search(r'class="card-name"[^>]*>(.*?)<', body)
    plat = re.search(r'data-platform="([^"]*)"', body)
    mkt = re.search(r'data-markets="([^"]*)"', body)
    rows.append((fam, name.group(1).strip() if name else '?', mkt.group(1) if mkt else '?'))
c = collections.Counter(r[0] for r in rows)
print('family tags:', dict(c))
seen = collections.Counter(r[1] for r in rows)
print('names appearing more than once:')
for n, k in seen.items():
    if k > 1:
        print('  ', k, n)
print('total cards:', len(rows))
