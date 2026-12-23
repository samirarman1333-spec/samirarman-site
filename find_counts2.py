import re, io, glob

num = re.compile(r'(\b\d+\b|ten|eleven|twelve|thirteen|fourteen|fifteen|عشر|أحد عشر|اثنا عشر|ثلاثة عشر|خمسة|ست)', re.I)
out = []
for f in sorted(glob.glob('docs/**/*.html', recursive=True)):
    h = io.open(f, encoding='utf-8').read()
    h = re.sub(r'<script.*?</script>', '', h, flags=re.S)
    txt = re.sub(r'<[^>]+>', ' ', h)
    txt = re.sub(r'\s+', ' ', txt)
    for m in re.finditer(r'[^.؛]{0,90}(gold|الذهب)[^.؛]{0,90}', txt, re.I):
        s = m.group(0).strip()
        if num.search(s):
            out.append((f, s[:200]))
seen = set()
for f, s in out:
    k = s[:50]
    if k in seen:
        continue
    seen.add(k)
    print(f, '|', s)
