import json, re

SHORT = json.load(open('data/eas-short.json', encoding='utf-8'))
EAS = json.load(open('data/eas.json', encoding='utf-8'))
plat = {e['slug']: e.get('platform') for e in EAS}

TF = re.compile(r'\b(M1|M5|M15|M30|H1|H4|D1|W1)\b')
META = re.compile(r'MetaTrader\s*[45]|ميتاتريدر\s*[45]')

print('=== AR descriptions with a timeframe but no إطار next to it')
for slug in sorted(SHORT):
    ar = SHORT[slug]['ar']
    for mm in TF.finditer(ar):
        window = ar[max(0, mm.start() - 40):mm.end() + 40]
        if 'إطار' not in window:
            print('%-32s %s' % (slug, window.replace('\n', ' ')))

print()
print('=== any mention of MetaTrader N in either language, with its platform')
for slug in sorted(SHORT):
    for lang in ('en', 'ar'):
        text = SHORT[slug][lang]
        for mm in META.finditer(text):
            print('%-32s %-5s %-3s %s' % (slug, plat.get(slug), lang,
                                          text[max(0, mm.start() - 50):mm.end() + 50].replace('\n', ' ')))
