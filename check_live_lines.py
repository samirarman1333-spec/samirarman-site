import io, re

checks = {
    'currency-strength-master-ea': r'point',
    'gold-hedging-ea': r'\b(6|11|16|21|25)\b',
    'hedge-gold-smart-arman': r'\b(20|14)\b',
    'hedging-forex-ea4': r'\b20\b',
    'mosalah-ea': r'(GBP|pair|Pairs)',
    'smart-counter-grid-pro': r'\b100\b',
    'the-king-hedging-forex-2r': r'\b20\b',
}
for slug, pat in checks.items():
    t = io.open('/tmp/mql5/live/%s.txt' % slug, encoding='utf-8').read()
    print('=' * 60)
    print(slug)
    for line in t.split('\n'):
        s = line.strip()
        if re.search(pat, s) and len(s) < 220:
            print('  ', s[:200])
