import io

s = io.open('shots_v4.py', encoding='utf-8').read()
s = s.replace('arman-gold-sniper', 'smart-hedging-armor')
s = s.replace('v4-ea-', 'v5-ea-')
io.open('shots_v5.py', 'w', encoding='utf-8').write(s)
print('written')
