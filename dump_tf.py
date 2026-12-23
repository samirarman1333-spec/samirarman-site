import json
SHORT = json.load(open('data/eas-short.json', encoding='utf-8'))
for slug in ('smart-hedging-armor', 'arman-gold-sniper', 'arman-gold-sniper-mt5', 'forex-dream-x',
             'gold-smart-ea-x2', 'arman-flying-martingale', 'arman-flying-different', 'arman-flying-ea-x3',
             'forex-safety', 'gold-gap-trading-ea', 'golden-gap-hunter', 'golden-gap-zone-recovery',
             'xau-smart-grid-pro'):
    print('###', slug)
    print('EN:', SHORT[slug]['en'])
    print('AR:', SHORT[slug]['ar'])
    print()
