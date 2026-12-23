import re, io, glob

pats = re.compile(r'(gold|الذهب|عشر|ten |twelve|thirteen)', re.I)
for f in ['docs/index.html', 'docs/ar/index.html', 'docs/strategies/index.html', 'docs/ea/index.html']:
    h = io.open(f, encoding='utf-8').read()
    h = re.sub(r'<script.*?</script>', '', h, flags=re.S)
    txt = re.sub(r'<[^>]+>', ' ', h)
    txt = re.sub(r'\s+', ' ', txt)
    hits = [m for m in re.finditer(r'[^.]{0,110}(gold|الذهب)[^.]{0,110}', txt, re.I)]
    print('=====', f, 'hits', len(hits))
    seen = set()
    for m in hits:
        s = m.group(0).strip()
        if re.search(r'\b(ten|twelve|thirteen|three|five|[0-9]+)\b|عشر|ثلاث', s, re.I):
            if s[:60] in seen:
                continue
            seen.add(s[:60])
            print('  *', s[:220])
