import io, re

s = io.open('data/site.json', encoding='utf-8').read()
for p in ['stays open source', 'MQL4 and MT5', 'thirty-five', 'delivered open source', 'يُسلّم مفتوح المصدر', 'مفتوح المصدر دخولًا']:
    for m in re.finditer(re.escape(p), s):
        print('---', repr(p))
        print(s[max(0, m.start() - 260):m.start() + 260].replace('\n', ' '))
        print()
