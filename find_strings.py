import io, re

s = io.open('data/site.json', encoding='utf-8').read()
pats = ['Open source in', 'open source in', 'stays open source', 'Three kinds of work', 'MQL4 and MT5',
        'US$100', 'thirty-five', 'خمسة وثلاثون', 'مفتوح المصدر', 'ثلاثة أنواع', 'أنواع العمل']
for p in pats:
    print(repr(p), '->', len(re.findall(re.escape(p), s)))
print()
# show the sentences around the privacy line and the payment threshold
for p in ['Open source in', 'US$100', 'Three kinds of work']:
    for m in re.finditer(re.escape(p), s):
        print('---', p)
        print(s[max(0, m.start() - 320):m.start() + 320].replace('\n', ' '))
        print()
