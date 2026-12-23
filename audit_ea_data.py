import json, re, glob, io, collections

eas = json.load(io.open('data/eas.json', encoding='utf-8'))
if isinstance(eas, dict):
    eas = list(eas.values())
print('eas:', len(eas))
print('keys:', list(eas[0].keys()))

print()
print('== markets per EA ==')
cnt = collections.Counter()
for e in eas:
    for m in e.get('markets', []):
        cnt[m] += 1
print(dict(cnt))
print()
print('== family per EA ==')
fam = collections.Counter(e.get('family') for e in eas)
print(dict(fam))
print()
print('== names and blurbs ==')
for e in eas:
    print(e['slug'], '|', e['name'], '|', e.get('platform'), '|', ','.join(e.get('markets', [])), '|', e.get('blurb_en', '')[:90])
