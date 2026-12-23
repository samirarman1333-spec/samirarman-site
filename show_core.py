import io, json

d = json.load(io.open('data/site.json', encoding='utf-8'))
print('how step4:', d['how']['steps'][3]['body']['en'])
print()
print('prices rows:', [(r['work']['en'], r['price']['en']) for r in d['prices']['rows']])
print()
print('faq:', [q['q']['en'] for q in d['questions']['items']])
