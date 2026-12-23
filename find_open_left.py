import io, json, re, glob

d = json.load(io.open('data/site.json', encoding='utf-8'))
print('work item 02 body en:', d['work']['items'][1]['body']['en'])
print('work item 02 body ar:', d['work']['items'][1]['body']['ar'])
print()
for f in sorted(glob.glob('docs/**/*.html', recursive=True)):
    h = io.open(f, encoding='utf-8').read()
    n = len(re.findall(r'(?i)open[- ]source', h))
    m = len(re.findall('مفتوح المصدر', h))
    if n or m:
        print(f, 'open-source:', n, '| ar:', m)
