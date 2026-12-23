import io, re, json

d = json.load(io.open('data/site.json', encoding='utf-8'))
print('links:', json.dumps(d['links'], ensure_ascii=False, indent=1))
print('contact keys:', list(d['contact'].keys()))
print('contact tg:', json.dumps(d['contact'].get('tg'), ensure_ascii=False)[:400])
print('footer:', json.dumps(d['footer'], ensure_ascii=False)[:400])
h = io.open('docs/ea/index.html', encoding='utf-8').read()
m = re.search(r'<footer.*?</footer>', h, re.S)
print('catalogue footer:', re.sub(r'\s+', ' ', m.group(0))[:700] if m else 'none')
