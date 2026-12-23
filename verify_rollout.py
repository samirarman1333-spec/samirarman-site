import glob, io, re, json

short = json.load(io.open('data/eas-short.json', encoding='utf-8'))
rows = []
for f in sorted(glob.glob('docs/ea/*/index.html')) + sorted(glob.glob('docs/ar/ea/*/index.html')):
    parts = f.split('/')
    slug = parts[2] if parts[1] == 'ea' else parts[3]
    lang = 'en' if parts[1] == 'ea' else 'ar'
    h = io.open(f, encoding='utf-8').read()
    rows.append({
        'slug': slug, 'lang': lang,
        'one': h.count('class="wrap ea-one"'),
        'sections': len(re.findall(r'<section', h)),
        'cover': 1 if 'class="ea-cover"' in h else 0,
        'cover_src': (re.search(r'class="ea-cover"[^>]*>\s*<img src="([^"]+)"', h) or [None, ''])[1] if 'ea-cover' in h else '',
        'mql5': 1 if 'class="ea-mql5"' in h else 0,
        'video': 1 if 'video-facade' in h else 0,
        'ytlink': 1 if 'youtube.com/watch' in h else 0,
        'desc': len(short.get(slug, {}).get(lang, '')),
        'h1': 1 if 'class="ea-h1"' in h else 0,
    })

print('pages:', len(rows))
print('missing ea-one:', [r['slug'] + '/' + r['lang'] for r in rows if not r['one']])
print('pages with <section>:', [r['slug'] + '/' + r['lang'] for r in rows if r['sections']])
print('missing cover (expected where no artwork):', sum(1 for r in rows if not r['cover']))
print('with cover:', sorted({r['slug'] for r in rows if r['cover']}))
print('missing mql5 link:', [r['slug'] for r in rows if not r['mql5']])
print('missing h1:', [r['slug'] for r in rows if not r['h1']])
print('videos:', sum(1 for r in rows if r['video']), 'of', len(rows))
print('video but no youtube fallback:', [r['slug'] for r in rows if r['video'] and not r['ytlink']])
lens = sorted(r['desc'] for r in rows)
print('description length min/median/max:', lens[0], lens[len(lens)//2], lens[-1])
print('empty descriptions:', [r['slug'] + '/' + r['lang'] for r in rows if not r['desc']])
