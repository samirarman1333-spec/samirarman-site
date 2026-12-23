import json, io, re

d = json.load(io.open('data/eas.json', encoding='utf-8'))
eas = list(d.values()) if isinstance(d, dict) else d
ea = next(e for e in eas if e['slug'] == 'gold-gap-trading-ea')
print('spec platform:', ea['platform'])
html = ea['desc_en_html']
for m in re.finditer(r'[^<>]{0,160}(MT4|MT5|MetaTrader 4|MetaTrader 5)[^<>]{0,160}', html):
    print('EN:', m.group(0).strip())
print()
ar = json.load(io.open('data/eas-ar.json', encoding='utf-8'))['gold-gap-trading-ea']['sections']
for sec in ar:
    print('AR H:', sec['h'])
    for p in sec['paras']:
        print('   ', p)
