import io, json

p = 'data/site.json'
d = json.load(io.open(p, encoding='utf-8'))
print('top keys:', list(d.keys()))
print('hero keys:', list(d['hero'].keys()))
print('facts:', json.dumps(d['hero']['facts'], ensure_ascii=False))
print('work keys:', list(d['work'].keys()))
print('work title:', json.dumps(d['work']['title'], ensure_ascii=False))
print('prices keys:', list(d['prices'].keys()))
for i, r in enumerate(d['prices']['rows']):
    print(i, json.dumps(r['covers'], ensure_ascii=False))
print('catalogue title:', json.dumps(d['catalogue']['title'], ensure_ascii=False))
print('work items:', [x['title']['en'] for x in d['work'].get('items', [])] if 'items' in d['work'] else 'no items key')
