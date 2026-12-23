import io, re

for slug in ('gold-hedging-ea', 'mosalah-ea'):
    t = io.open('/tmp/mql5/live/%s.txt' % slug, encoding='utf-8').read()
    i = max(t.find('Overview'), t.find('Version:'))
    print('=' * 70)
    print(slug)
    print(re.sub(r'\n{2,}', '\n', t[i:i + 2200]))
