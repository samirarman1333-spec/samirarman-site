import io, re

for f in ('docs/ar/index.html', 'docs/ar/request/index.html'):
    h = io.open(f, encoding='utf-8').read()
    for m in re.finditer('مفتوح المصدر', h):
        frag = re.sub(r'<[^>]+>', ' ', h[max(0, m.start() - 180):m.start() + 140])
        print(f, '|', re.sub(r'\s+', ' ', frag).strip()[:240])
        print()
