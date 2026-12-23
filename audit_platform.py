import re, io, glob, json

eas = json.load(io.open('data/eas.json', encoding='utf-8'))
if isinstance(eas, dict):
    eas = list(eas.values())
spec = {e['slug']: e['platform'] for e in eas}

PL = re.compile(r'(MT4|MT5|MetaTrader 4|MetaTrader 5)')
CROSS = re.compile(r'(version|published separately|النسخة|نسخة|منشورة|ينشر|بشكل منفصل)', re.I)


def norm(tok):
    return 'MT4' if tok in ('MT4', 'MetaTrader 4') else 'MT5'


rows = []
for f in sorted(glob.glob('docs/ea/*/index.html')) + sorted(glob.glob('docs/ar/ea/*/index.html')):
    parts = f.split('/')
    slug = parts[2] if parts[1] == 'ea' else parts[3]
    lang = 'en' if parts[1] == 'ea' else 'ar'
    h = io.open(f, encoding='utf-8').read()
    h = re.sub(r'<script.*?</script>', '', h, flags=re.S)
    main = re.search(r'<main.*?</main>', h, re.S)
    body = main.group(0) if main else h
    chunks = re.split(r'<h([23])[^>]*>(.*?)</h\1>', body, flags=re.S)
    sections = [('(top)', chunks[0])]
    for i in range(1, len(chunks), 3):
        sections.append((re.sub(r'<[^>]+>', '', chunks[i + 1]).strip(), chunks[i + 2] if i + 2 < len(chunks) else ''))
    mism = []
    cross = 0
    for sec, chunk in sections:
        txt = re.sub(r'<[^>]+>', ' ', chunk)
        txt = re.sub(r'\s+', ' ', txt).strip()
        for s in re.split(r'(?<=[.!?])\s+', txt):
            s = s.strip()
            if not s:
                continue
            found = {norm(x) for x in PL.findall(s)}
            if not found:
                continue
            if found == {spec[slug]}:
                continue
            if CROSS.search(s):
                cross += 1
                continue
            mism.append((sec, s[:230]))
    rows.append({'page': slug, 'lang': lang, 'spec': spec[slug], 'cross': cross, 'mism': mism})

bad = [r for r in rows if r['mism']]
print('pages checked:', len(rows), '| pages with a platform mismatch:', len(bad))
for r in bad:
    print()
    print('###', r['page'], '|', r['lang'], '| spec', r['spec'])
    for sec, s in r['mism']:
        print('   [%s] %s' % (sec, s))
print()
print('pages with only legitimate cross-references:', sum(1 for r in rows if r['cross'] and not r['mism']))
