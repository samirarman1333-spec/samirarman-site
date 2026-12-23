import glob, re, os

tf_re = re.compile(r'\b(M1|M5|M15|M30|H1|H4|D1|W1|MN1)\b')
plat_re = re.compile(r'(MT4|MT5|MetaTrader 4|MetaTrader 5)')


def norm(p):
    return 'MT4' if p in ('MT4', 'MetaTrader 4') else 'MT5'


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


for f in sorted(glob.glob('/tmp/ea-txt/*.txt')):
    t = open(f, encoding='utf-8').read()
    page = os.path.basename(f)[:-4]
    lines = [l.strip() for l in t.split('\n') if l.strip()]

    def after(*labels):
        for lab in labels:
            for i, l in enumerate(lines):
                if l == lab and i + 1 < len(lines):
                    return lines[i + 1]
        return None

    plat = after('Platform', 'المنصة')
    mkt = after('Market', 'السوق')
    plats = set()
    plat_s = []
    tf_s = []
    for s in sents(t):
        if 'MQL4 · MQL5' in s:
            continue
        fp = {norm(x) for x in plat_re.findall(s)}
        if fp:
            plats |= fp
            plat_s.append((sorted(fp), s))
        ftf = set(tf_re.findall(s))
        if ftf:
            tf_s.append((sorted(ftf), s))
    flags = []
    if len(plats) > 1:
        flags.append('PLATFORM')
    tfall = set().union(*[set(x[0]) for x in tf_s]) if tf_s else set()
    if len(tfall) > 1:
        flags.append('TIMEFRAMES')
    if not flags:
        continue
    print('###', page, '| spec:', plat, '/', mkt, '| flags:', ','.join(flags))
    if 'PLATFORM' in flags:
        for p, s in plat_s:
            print('   PL', p, s)
    if 'TIMEFRAMES' in flags:
        for p, s in tf_s:
            print('   TF', p, s)
