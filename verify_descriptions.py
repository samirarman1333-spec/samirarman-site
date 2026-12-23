import io, json, re, os

d = json.load(io.open('data/eas-short.json', encoding='utf-8'))
SYM = re.compile(r'\b(XAUUSD|XAGUSD|BTCUSD|ETHUSD|EURUSD|GBPUSD|USDJPY|GBPJPY|EURJPY|AUDCAD|USDCAD|AUDUSD|NZDUSD|USDCHF|EURGBP|GBPAUD|AUD|CAD|CHF|NZD)\b')
TF = re.compile(r'\b(M1|M5|M15|M30|H1|H4|D1)\b')
PL = re.compile(r'(MT4|MT5|MetaTrader 4|MetaTrader 5)')

problems = []
for slug, texts in sorted(d.items()):
    p = '/tmp/mql5/live/%s.txt' % slug
    if not os.path.exists(p):
        problems.append((slug, 'no live text'))
        continue
    live = io.open(p, encoding='utf-8').read()
    low = live.lower()
    en = texts['en']
    for sym in set(SYM.findall(en)):
        if sym not in live:
            problems.append((slug, 'symbol not on live page: %s' % sym))
    for tf in set(TF.findall(en)):
        if tf not in live:
            problems.append((slug, 'timeframe not on live page: %s' % tf))
    plats = {x.replace('MetaTrader ', 'MT') for x in PL.findall(en)}
    if plats:
        for pl in plats:
            if pl not in live:
                problems.append((slug, 'platform not on live page: %s' % pl))
    # distinctive numbers in words
    words = {'seven': 'seven', 'twenty': 'twenty', 'hundred': 'hundred', 'fourteen': 'fourteen',
             'twenty-one': 'twenty-one', 'eleven': 'eleven', 'sixteen': 'sixteen'}
    for w in words:
        if w in en.lower() and w not in low:
            problems.append((slug, 'number word not on live page: %s' % w))

print('descriptions checked:', len(d))
print('problems:', len(problems))
for p in problems:
    print(' -', p[0], '|', p[1])
