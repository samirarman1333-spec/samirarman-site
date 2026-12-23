import glob, re, os, json

SYM = {
    'XAUUSD': 'gold', 'GOLD': 'gold', 'XAGUSD': 'silver',
    'BTCUSD': 'bitcoin', 'BTC': 'bitcoin', 'ETHUSD': 'eth',
    'US30': 'index', 'NAS100': 'index', 'SPX500': 'index', 'GER40': 'index',
}
FX = re.compile(r'\b(EURUSD|GBPUSD|USDJPY|GBPJPY|EURJPY|AUDCAD|USDCAD|AUDUSD|NZDUSD|USDCHF|EURGBP|EURCHF|AUDJPY|CADJPY|CHFJPY|EURAUD|GBPAUD|GBPCAD|NZDJPY|USDTRY|EURTRY)\b')

def sents(t):
    out = []
    for line in t.split('\n'):
        line = line.strip()
        if not line:
            continue
        for s in re.split(r'(?<=[.!?])\s+', line):
            if s.strip():
                out.append(s.strip())
    return out

def spec(t):
    lines = [l.strip() for l in t.split('\n') if l.strip()]
    def after(*labels):
        for lab in labels:
            for i, l in enumerate(lines):
                if l == lab and i + 1 < len(lines):
                    return lines[i + 1]
        return None
    return after('Platform', 'المنصة'), after('Market', 'السوق')

rows = []
for f in sorted(glob.glob('/tmp/ea-txt/*.txt')):
    t = open(f, encoding='utf-8').read()
    page = os.path.basename(f)[:-4]
    plat, mkt = spec(t)
    fx = set()
    gold = False
    btc = False
    for s in sents(t):
        for m in FX.findall(s):
            fx.add(m)
        if re.search(r'XAUUSD|Gold\b|الذهب', s):
            gold = True
        if re.search(r'BTCUSD|\bBitcoin\b|بيتكوين', s):
            btc = True
    mk = (mkt or '').strip()
    flag = None
    if mk in ('Gold', 'الذهب') and fx:
        flag = 'market says gold, page names FX pairs: ' + ','.join(sorted(fx))
    elif mk in ('Forex', 'الفوركس') and btc and not fx:
        flag = 'market says forex, page is about bitcoin'
    elif mk in ('Bitcoin', 'بيتكوين') and fx:
        flag = 'market says bitcoin, page names FX pairs: ' + ','.join(sorted(fx))
    rows.append({'page': page, 'platform': plat, 'market': mkt,
                 'fx': sorted(fx), 'gold': gold, 'btc': btc, 'flag': flag})

print('== market flags ==')
for r in rows:
    if r['flag']:
        print(r['page'], '|', r['platform'], '|', r['market'], '|', r['flag'])

print()
print('== page inventory ==')
for r in rows:
    print(r['page'], '|', r['platform'], '|', r['market'], '| fx:', ','.join(r['fx']) or '-', '| gold:', r['gold'], '| btc:', r['btc'])

print()
print('== repeated numbers per parameter ==')
pat = re.compile(r'\b([A-Z][A-Za-z]+(?:_[A-Za-z]+)*)\b[^.\n]{0,40}?(\d+(?:\.\d+)?)')
for f in sorted(glob.glob('/tmp/ea-txt/*.txt')):
    t = open(f, encoding='utf-8').read()
    page = os.path.basename(f)[:-4]
    found = {}
    for s in sents(t):
        for name, num in pat.findall(s):
            if name.lower() in ('mql4', 'mql5', 'mt4', 'mt5', 'samir', 'arman', 'expert'):
                continue
            found.setdefault(name, set()).add(num)
    multi = {k: sorted(v) for k, v in found.items() if len(v) > 1}
    if multi:
        print(page, '|', json.dumps(multi, ensure_ascii=False))
