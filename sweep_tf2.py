import json, re

SHORT = json.load(open('data/eas-short.json', encoding='utf-8'))
EAS = json.load(open('data/eas.json', encoding='utf-8'))
plat = {e['slug']: e.get('platform') for e in EAS}
name = {e['slug']: e.get('name') for e in EAS}

TF = re.compile(r'\b(M1|M5|M15|M30|H1|H4|D1|W1)\b')
PLAT = re.compile(r'\b(MT4|MT5)\b')

for slug in sorted(SHORT):
    v = SHORT[slug]
    en, ar = v['en'], v['ar']
    hits = []
    for mm in TF.finditer(en):
        hits.append('TF  ...' + en[max(0, mm.start() - 55):mm.end() + 55].replace('\n', ' '))
    for mm in PLAT.finditer(en):
        hits.append('PLAT...' + en[max(0, mm.start() - 45):mm.end() + 45].replace('\n', ' '))
    if hits:
        print('## %-34s %-5s %s' % (slug, plat.get(slug), name.get(slug)))
        for h in hits:
            print('    ', h)
print('\n---- arabic mentions of إطار / منصة')
for slug in sorted(SHORT):
    ar = SHORT[slug]['ar']
    for kw in ('إطار', 'منصة'):
        for mm in re.finditer(kw, ar):
            print('%-34s %s' % (slug, ar[max(0, mm.start() - 45):mm.end() + 45].replace('\n', ' ')))
