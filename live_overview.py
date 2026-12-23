import io, re, sys

slugs = sys.argv[1:]
for slug in slugs:
    t = io.open('/tmp/mql5/live/%s.txt' % slug, encoding='utf-8').read()
    i = t.find('Overview')
    if i < 0:
        i = max(t.find('Version:'), 0)
    print('=' * 70)
    print(slug)
    print(re.sub(r'\n{2,}', '\n', t[i:i + 1100]))
