import json
import io

# --- English: replace the recommended timeframe line on Hedging Forex EA1
path = 'data/eas.json'
raw = io.open(path, encoding='utf-8').read()
old = '<p><strong>Recommended timeframe:</strong> M15 (15-minute chart)</p>'
new = ('<p><strong>Timeframe:</strong> this EA does not work from indicators, '
       'so the timeframe does not change its result.</p>')
assert raw.count(old) == 1, raw.count(old)
raw = raw.replace(old, new)
io.open(path, 'w', encoding='utf-8').write(raw)
json.load(io.open(path, encoding='utf-8'))
print('en patched')

# --- Arabic: add the same statement to the how-to-use section
path = 'data/eas-ar.json'
d = json.load(io.open(path, encoding='utf-8'))
secs = d['hedging-forex-ea1']['sections']
target = next(s for s in secs if s['h'] == 'كيف تستخدمه')
sentence = 'المستشار لا يعمل بمؤشرات، لذلك لا يغيّر الإطار الزمني نتيجته.'
if sentence not in target['paras']:
    target['paras'].append(sentence)
io.open(path, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
print('ar patched')
