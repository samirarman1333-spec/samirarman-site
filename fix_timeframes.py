import json, io

P = 'data/eas-short.json'
d = json.load(open(P, encoding='utf-8'))

EN = [
    ('smart-hedging-armor', 'It runs on M5, on a hedging account.',
     'It runs on the M5 timeframe, on a hedging account.'),
    ('arman-gold-sniper', 'It runs on M5.', 'It runs on the M5 timeframe.'),
    ('arman-gold-sniper-mt5', 'It runs on M5.', 'It runs on the M5 timeframe.'),
    ('forex-dream-x', 'and runs on M30.', 'and runs on the M30 timeframe.'),
    ('gold-smart-ea-x2', 'and it runs on M5.', 'and it runs on the M5 timeframe.'),
    ('arman-flying-martingale', 'it runs on M5 for gold and from M15 to H1 on forex pairs.',
     'it runs on the M5 timeframe for gold and from M15 to H1 on forex pairs.'),
    ('arman-flying-different', 'and runs from M15 to H4.', 'and runs on timeframes from M15 to H4.'),
    ('arman-flying-ea-x3', 'from M15 upward.', 'on timeframes from M15 upward.'),
    ('forex-safety', 'trades gold on M5, and the major pairs with it.',
     'trades gold on the M5 timeframe, and the major pairs with it.'),
    ('gold-gap-trading-ea', 'The trend is read on M15 with a 21-period moving average while the trade is executed on M5',
     'The trend is read on the M15 timeframe with a 21-period moving average while the trade is executed on the M5 timeframe'),
    ('golden-gap-hunter', 'works the gaps on gold at M5, but only in the direction the larger trend is already going, checked on M1, M15 and M30.',
     'works the gaps on gold on the M5 timeframe, but only in the direction the larger trend is already going, checked on the M1, M15 and M30 timeframes.'),
    ('golden-gap-zone-recovery', 'hunts gaps on gold at M5 and only trades one that price comes back to test.',
     'hunts gaps on gold on the M5 timeframe and only trades one that price comes back to test.'),
    ('golden-gap-zone-recovery', 'read across M30, M15 and M1,', 'read across the M30, M15 and M1 timeframes,'),
    ('xau-smart-grid-pro', 'the trend is confirmed on H1 before anything is executed on M5.',
     'the trend is confirmed on the H1 timeframe before anything is executed on the M5 timeframe.'),
]

AR = [
    ('arman-flying-martingale', 'ويعمل على M5 للذهب ومن M15 إلى H1 لأزواج الفوركس.',
     'ويعمل على إطار M5 للذهب ومن إطار M15 إلى H1 لأزواج الفوركس.'),
    ('gold-gap-trading-ea', 'يُقرأ الاتجاه على M15 بمتوسط 21، وتُنفَّذ الصفقة على M5،',
     'يُقرأ الاتجاه على إطار M15 بمتوسط 21، وتُنفَّذ الصفقة على إطار M5،'),
    ('golden-gap-hunter', 'بعد التحقق عليه على M1 وM15 وM30.',
     'بعد التحقق عليه على إطارات M1 وM15 وM30.'),
    ('golden-gap-zone-recovery', 'يُقرأ على M30 وM15 وM1،', 'يُقرأ على إطارات M30 وM15 وM1،'),
    ('xau-smart-grid-pro', 'ويُؤكَّد الاتجاه على H1 قبل التنفيذ على M5.',
     'ويُؤكَّد الاتجاه على إطار H1 قبل التنفيذ على إطار M5.'),
]

for lang, pairs in (('en', EN), ('ar', AR)):
    for slug, old, new in pairs:
        text = d[slug][lang]
        assert text.count(old) == 1, (lang, slug, old[:50], text.count(old))
        d[slug][lang] = text.replace(old, new)
        print('%-30s %s' % (slug, lang))

json.dump(d, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
open(P, 'a', encoding='utf-8').write('\n')
print('written')
