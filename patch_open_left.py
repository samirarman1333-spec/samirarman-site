import io, json, ast

# --- site.json: the work item body and anything else still saying open-source
p = 'data/site.json'
d = json.load(io.open(p, encoding='utf-8'))
for it in d['work']['items']:
    for lang in ('en', 'ar'):
        body = it['body'][lang]
        body = body.replace('from your open-source file', 'from your source file')
        body = body.replace('من ملفك المفتوح المصدر', 'من ملفك المصدري')
        body = body.replace('your open-source file', 'your source file')
        it['body'][lang] = body
io.open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')

# --- build.py: the request page intro line
p = 'build.py'
s = io.open(p, encoding='utf-8').read()
reps = [
    ('ويُسلّم مفتوح المصدر', 'ويُسلَّم كودًا كاملًا يبقى لك'),
    ('delivered open source', 'delivered as full source that stays yours'),
]
for old, new in reps:
    n = s.count(old)
    print('build.py', repr(old[:40]), n)
    s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8').write(s)
ast.parse(s)
print('done')
