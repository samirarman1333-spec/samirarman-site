import glob, re, collections

titles = collections.Counter()
bad = []
for f in sorted(glob.glob('docs/**/index.html', recursive=True)):
    h = open(f, encoding='utf-8').read()
    m = re.search(r'<title>(.*?)</title>', h, re.S)
    t = m.group(1).strip() if m else 'NO TITLE'
    titles[t] += 1
    alts = re.findall(r'<link rel="alternate" hreflang="([a-zA-Z-]+)" href="([^"]+)">', h)
    langs = [a[0] for a in alts]
    if langs != ['en', 'ar', 'x-default']:
        bad.append((f, 'hreflang', langs))
    else:
        en, ar, xd = alts[0][1], alts[1][1], alts[2][1]
        if xd != en:
            bad.append((f, 'x-default not en', xd))
        if f.startswith('docs/ar/') and '/ar/' not in ar:
            bad.append((f, 'ar alt wrong', ar))
        if not f.startswith('docs/ar/') and '/ar/' not in ar:
            bad.append((f, 'ar alt wrong', ar))
        if f.startswith('docs/ar/') and '/ar/' in en:
            bad.append((f, 'en alt wrong', en))

print('pages:', sum(titles.values()))
dupes = {t: c for t, c in titles.items() if c > 1}
print('duplicate titles:', len(dupes))
for t, c in list(dupes.items())[:10]:
    print('  ', c, t)
print('hreflang problems:', len(bad))
for b in bad[:10]:
    print('  ', b)
print('sample ar title:', re.search(r'<title>(.*?)</title>', open('docs/ar/ea/gold-gap-trading-ea/index.html', encoding='utf-8').read()).group(1))
print('sample en title:', re.search(r'<title>(.*?)</title>', open('docs/ea/gold-gap-trading-ea/index.html', encoding='utf-8').read()).group(1))
