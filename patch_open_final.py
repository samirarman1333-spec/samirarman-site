import io, json, ast

# --- site.json: service 02, both languages ---------------------------------
p = 'data/site.json'
d = json.load(io.open(p, encoding='utf-8'))
it = d['work']['items'][1]
it['body']['en'] = ("Something in your file does not work, or you want a break-even, a trailing stop, a time "
                    "filter, lot size rules or an extra entry condition. I work on your source, so I need the "
                    ".mq4 or .mq5 file rather than a compiled EX4 or EX5.")
it['body']['ar'] = ("شيء في ملفك لا يعمل، أو تريد إضافة نقطة التعادل أو التريلينغ ستوب أو فلتر وقت أو قواعد "
                    "لحجم اللوت أو شرط دخول إضافي. أعمل على ملفك المصدري، فأحتاج ملف mq4 أو mq5، لا ملفًا "
                    "مُجمَّعًا بصيغة EX4 أو EX5.")
io.open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')

# --- build.py: the request page card for the same service ------------------
p = 'build.py'
s = io.open(p, encoding='utf-8').read()
reps = [
    ('"body": {"en": "Written in MQL4 or MQL5 from your specification, delivered as open source.",',
     '"body": {"en": "Written in MQL4 or MQL5 from your specification, delivered as full source that stays yours.",'),
    ('"ar": "مكتوب بـ MQL4 أو MQL5 من مواصفاتك، ويُسلّم مفتوح المصدر."',
     '"ar": "مكتوب بـ MQL4 أو MQL5 من مواصفاتك، ويُسلَّم كودًا كاملًا يبقى لك."'),
]
for old, new in reps:
    print('build.py hit', s.count(old), old[:50])
    s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8').write(s)
ast.parse(s)
print('done')
