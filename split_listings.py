import json, io, glob, os, re

urls = {}
d = json.load(io.open('data/eas.json', encoding='utf-8'))
eas = list(d.values()) if isinstance(d, dict) else d
for e in eas:
    urls[e['url'].rstrip('/')] = e['slug']

os.makedirs('/tmp/mql5/txt', exist_ok=True)
found = {}
for f in sorted(glob.glob('/tmp/mql5/m?.json')):
    items = json.load(io.open(f, encoding='utf-8'))
    for it in items:
        u = it['url'].rstrip('/')
        slug = urls.get(u)
        if not slug:
            print('UNMATCHED', u)
            continue
        io.open('/tmp/mql5/txt/%s.txt' % slug, 'w', encoding='utf-8').write(it.get('text') or '')
        found[slug] = len(it.get('text') or '')
print('listings saved:', len(found), 'of', len(eas))
missing = [e['slug'] for e in eas if e['slug'] not in found]
print('missing:', missing)

# what each listing says about platform, timeframe, symbols
for slug in sorted(found):
    t = io.open('/tmp/mql5/txt/%s.txt' % slug, encoding='utf-8').read()
    plat = re.findall(r'MetaTrader [45]|MT[45]', t)
    tf = sorted(set(re.findall(r'\b(M1|M5|M15|M30|H1|H4|D1|W1)\b', t)))
    print(slug, '| plat:', sorted(set(plat))[:4], '| tf:', tf, '| chars:', found[slug])
