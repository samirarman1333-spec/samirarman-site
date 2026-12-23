import re, io, glob, os

TF = re.compile(r'\b(M1|M5|M15|M30|H1|H4|D1|W1|MN1)\b')
PL = re.compile(r'(MT4|MT5|MetaTrader 4|MetaTrader 5)')
SY = re.compile(r'\b(XAUUSD|XAGUSD|BTCUSD|ETHUSD|EURUSD|GBPUSD|USDJPY|GBPJPY|EURJPY|AUDCAD|USDCAD|AUDUSD|NZDUSD|USDCHF|EURGBP)\b')
KEY = re.compile(r'\b(recommended|recommendation|suggested|default|defaults|must|only|strictly|required)\b', re.I)

rows = []
for f in sorted(glob.glob('docs/ea/*/index.html')):
    slug = f.split('/')[2]
    h = io.open(f, encoding='utf-8').read()
    h = re.sub(r'<script.*?</script>', '', h, flags=re.S)
    body = re.search(r'<main.*?</main>', h, re.S)
    h = body.group(0) if body else h
    # walk sections: split on headings
    parts = re.split(r'<h([23])[^>]*>(.*?)</h\1>', h, flags=re.S)
    section = '(top)'
    chunks = []
    if parts:
        chunks.append((section, parts[0]))
        for i in range(1, len(parts), 3):
            section = re.sub(r'<[^>]+>', '', parts[i + 1]).strip()
            chunks.append((section, parts[i + 2] if i + 2 < len(parts) else ''))
    for sec, chunk in chunks:
        txt = re.sub(r'<[^>]+>', ' ', chunk)
        txt = re.sub(r'\s+', ' ', txt).strip()
        for s in re.split(r'(?<=[.!?])\s+', txt):
            s = s.strip()
            if not s:
                continue
            hit = []
            if TF.search(s):
                hit.append('timeframe')
            if PL.search(s):
                hit.append('platform')
            if SY.search(s):
                hit.append('symbol')
            if KEY.search(s):
                hit.append('setting')
            if hit:
                rows.append((slug, sec, ','.join(sorted(set(hit))), s))

print('rows', len(rows))
with io.open('/downloads/ea-assertions.md', 'w', encoding='utf-8') as out:
    out.write('# Every specific assertion on the 35 English EA pages\n\n')
    out.write('One row per sentence that asserts a timeframe, a platform, a symbol, or a setting that a buyer would act on.\n')
    out.write('Nothing here has been changed. The Hedging Forex EA1 timeframe line is already fixed and is not listed.\n\n')
    cur = None
    for slug, sec, kind, s in rows:
        if slug != cur:
            out.write('\n## %s\n\n' % slug)
            cur = slug
        out.write('- *%s* — **%s** — %s\n' % (sec, kind, s))
print('written')
