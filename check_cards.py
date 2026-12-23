import re, io
s = io.open('docs/ea/index.html', encoding='utf-8').read()
print('cards:', len(re.findall(r'class="card', s)))
print('tag spans:', len(re.findall(r'<span class="tag[^>]*>', s)))
for slug in ('arman-gold-sniper', 'hedging-forex-ea1', 'forex-safety', 'gold-smart-ea-x2',
             'hedging-forex-ea1-mt5-ar', 'the-king-hedging-forex-2r-mt5'):
    i = s.find('/ea/%s/"' % slug)
    seg = s[i:i + 1200]
    kind = 'cover' if 'plate-cover' in seg else 'plate'
    blend = ' blend' if 'plate-cover blend' in seg else ''
    foot = re.search(r'<div class="card-foot">(.*?)</div>', seg, re.S)
    print('## %-30s %-6s %-6s foot: %s' % (slug, kind, blend,
                                           re.sub(r'\s+', ' ', foot.group(1))[:110] if foot else '?'))
