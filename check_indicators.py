import io, json, os, re

d = json.load(io.open('data/eas-short.json', encoding='utf-8'))
IND = ['Bollinger', 'ATR', 'ADX', 'RSI', 'MACD', 'ZigZag', 'SuperTrend', 'Fibonacci', 'Moving Average',
       'moving average', 'break-even', 'break even', 'trailing', 'hedge', 'grid', 'martingale',
       'dashboard', 'panel', 'equity', 'slippage', 'session', 'spread']

for slug, texts in sorted(d.items()):
    p = '/tmp/mql5/live/%s.txt' % slug
    if not os.path.exists(p):
        continue
    live = io.open(p, encoding='utf-8').read().lower()
    en = texts['en']
    missing = [t for t in IND if t.lower() in en.lower() and t.lower() not in live]
    if missing:
        print(slug, '| claims not on live page:', missing)
