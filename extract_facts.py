import io, os, re, glob, json

slugs = []
d = json.load(io.open('data/eas.json', encoding='utf-8'))
eas = list(d.values()) if isinstance(d, dict) else d
for e in eas:
    slugs.append((e['slug'], e['name'], e['platform']))

LABELS = [
    ('platform', r'^(?:Platform|Terminal)\s*[:\-]'),
    ('symbols', r'^(?:Symbol|Symbols|Pairs|Trading symbols|Instruments)\s*[:\-]'),
    ('timeframe', r'^(?:Timeframe|Timeframes|Time frame)\s*[:\-]'),
    ('money', r'^(?:Lot|Lots|Initial lot|Starting lot|Fixed lot|Minimum deposit|Min deposit|Deposit|Starting capital|Minimum balance|Balance|Leverage|Risk|MaxRisk|Max risk|Money management|Lot size)\s*[:\-]'),
]

rows = []
for slug, name, plat in slugs:
    full = '/tmp/mql5/tail/%s.txt' % slug
    fetched = '/tmp/mql5/txt/%s.txt' % slug
    src = full if os.path.exists(full) else fetched
    t = io.open(src, encoding='utf-8').read() if os.path.exists(src) else ''
    found = {'platform': [], 'symbols': [], 'timeframe': [], 'money': []}
    for line in t.split('\n'):
        s = line.strip().lstrip('-*• ').strip()
        if not s or len(s) > 160:
            continue
        for key, pat in LABELS:
            if re.match(pat, s, re.I) and len(found[key]) < 4:
                found[key].append(s)
    # fallback: catch a fact stated in prose rather than as a labelled line
    if not found['platform']:
        for line in t.split('\n'):
            s2 = line.strip()
            if re.search(r'MetaTrader [45]|MT[45]', s2) and len(s2) < 200:
                found['platform'].append(s2)
                break
    if not found['symbols']:
        for line in t.split('\n'):
            s2 = line.strip()
            if re.search(r'XAUUSD|[A-Z]{6}\b', s2) and len(s2) < 200:
                found['symbols'].append(s2)
                break
    if not found['timeframe']:
        for line in t.split('\n'):
            s2 = line.strip()
            if re.search(r'\b(M1|M5|M15|M30|H1|H4|D1)\b', s2) and len(s2) < 200:
                found['timeframe'].append(s2)
                break
    if not found['money']:
        for line in t.split('\n'):
            s2 = line.strip()
            if re.search(r'(USD|\$)\s?\d|\d+\s?USD', s2) and len(s2) < 200:
                found['money'].append(s2)
                break
    rows.append({'slug': slug, 'name': name, 'spec': plat,
                 'source': 'full page' if os.path.exists(full) else 'fetched text',
                 'facts': found})

with io.open('/downloads/ea-listing-facts.md', 'w', encoding='utf-8') as out:
    out.write('# The facts a buyer relies on, product by product, from the MQL5 listing\n\n')
    out.write('Source: the product listing itself. "full page" means the whole rendered page was read in a browser; '
              '"fetched text" means the listing as fetched, which is complete except for the six long ones noted in the report.\n\n')
    for r in rows:
        out.write('## %s  (%s, site says %s)\n\n' % (r['name'], r['slug'], r['spec']))
        out.write('- source: %s\n' % r['source'])
        for key in ('platform', 'symbols', 'timeframe', 'money'):
            if r['facts'][key]:
                for line in r['facts'][key]:
                    out.write('- %s: %s\n' % (key, line))
            else:
                out.write('- %s: the listing does not state this\n' % key)
        out.write('\n')

empty = [r['slug'] for r in rows if not any(r['facts'].values())]
print('products:', len(rows), '| with nothing extracted:', len(empty))
print('empty:', empty[:10])
print('full page sources:', sum(1 for r in rows if r['source'] == 'full page'))
