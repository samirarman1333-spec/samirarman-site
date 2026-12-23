import io, json, re, subprocess

subprocess.run(['git', 'checkout', '--', 'data/eas.json'], check=True)
raw = io.open('data/eas.json', encoding='utf-8').read()

start = raw.index('"slug": "gold-gap-trading-ea"')
end = raw.index('"slug": "gold-martingale-smart-ea"')
slice_ = raw[start:end]
print('slice len', len(slice_), 'MT4 mentions:', len(re.findall('MetaTrader 4', slice_)))

new = slice_.replace('Platform: MetaTrader 4', 'Platform: MetaTrader 5')
new = new.replace('install it in MetaTrader 4.', 'install it in MetaTrader 5.')
new = new.replace('A VPS keeps MetaTrader 4 running while your computer is off.',
                  'A VPS keeps MetaTrader 5 running while your computer is off.')
print('after:', len(re.findall('MetaTrader 4', new)))

raw = raw[:start] + new + raw[end:]
io.open('data/eas.json', 'w', encoding='utf-8').write(raw)
json.load(io.open('data/eas.json', encoding='utf-8'))
print('ok, file-wide MT4 install lines:', raw.count('install it in MetaTrader 4.'))
