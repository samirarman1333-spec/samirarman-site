import io, json, re, sys
sys.path.insert(0, '.')

# pull EAS_SHORT and EAS out of build.py without running the build
src = io.open('build.py', encoding='utf-8').read()
m = re.search(r'^EAS_SHORT = ', src, re.M)
start = m.start()
end = src.find('\n\n\n', start)
block = src[start:end]
ns = {"json": json, "os": __import__("os")}
exec(block, ns)
EAS_SHORT = ns['EAS_SHORT']

TF = re.compile(r'\b(M1|M5|M15|M30|H1|H4|D1|W1|MN)\b')
PLAT = re.compile(r'\b(MT4|MT5)\b')

eas = json.load(open('data/eas.json', encoding='utf-8')) if False else None

print('products with a short description:', len(EAS_SHORT))
for slug, v in sorted(EAS_SHORT.items()):
    en = v['en'] if isinstance(v, dict) and 'en' in v else None
    ar = v['ar'] if isinstance(v, dict) and 'ar' in v else None
    if en is None:
        print('ODD', slug, type(v), str(v)[:120])
        continue
    hits = []
    for mm in TF.finditer(en):
        a = max(0, mm.start() - 60)
        b = min(len(en), mm.end() + 60)
        hits.append('EN...' + en[a:b].replace('\n', ' '))
    for mm in PLAT.finditer(en):
        a = max(0, mm.start() - 50)
        b = min(len(en), mm.end() + 50)
        hits.append('EN-PLAT...' + en[a:b].replace('\n', ' '))
    if hits:
        print('\n##', slug)
        for h in hits:
            print('   ', h)
