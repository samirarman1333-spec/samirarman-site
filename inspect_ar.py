import json

d = json.load(open('data/eas-ar.json', encoding='utf-8'))
for slug in ('hedging-forex-ea1', 'hedging-forex-ea1-mt5-ar'):
    print('=====', slug)
    for sec in d[slug]['sections']:
        print('  H:', sec['h'])
        for p in sec['paras']:
            print('    -', p)
