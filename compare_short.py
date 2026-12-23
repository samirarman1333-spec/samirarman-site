import io, re, glob, json

def listing_facts(slug):
    t = io.open('/tmp/mql5/txt/%s.txt' % slug, encoding='utf-8').read()
    out = []
    for line in t.split('\n'):
        s = line.strip()
        if re.search(r'^(Platform|Symbol|Symbols|Timeframe|Timeframes|Recommended|Minimum deposit|Leverage|Account|VPS|Lot|Trading style|Pairs)\b', s, re.I) \
           or re.search(r'(MetaTrader [45]|MT[45])', s) and len(s) < 220:
            out.append(s)
    return out[:25]

def site_facts(slug):
    h = io.open('docs/ea/%s/index.html' % slug, encoding='utf-8').read()
    m = re.search(r'<h[23][^>]*>[^<]*[Rr]ecommended[^<]*</h[23]>(.*?)(<h[23]|</section>)', h, re.S)
    block = re.sub(r'<[^>]+>', ' ', m.group(1)) if m else ''
    block = re.sub(r'\s+', ' ', block).strip()
    return block[:400]

for slug in ['ninja-forex-ea', 'the-king-hedging-forex', 'gold-smart-ea-x2',
             'forex-safety-ea2', 'xau-smart-trend-ea-x1', 'hedging-forex-ea1-mt5-ar']:
    print('=' * 70)
    print(slug)
    print('-- listing says:')
    for s in listing_facts(slug):
        print('   ', s[:200])
    print('-- site setup block says:')
    print('   ', site_facts(slug))
