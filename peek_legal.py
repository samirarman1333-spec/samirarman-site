import io
for f in ('docs/privacy/index.html', 'docs/ar/refund/index.html'):
    s = io.open(f, encoding='utf-8').read()
    i = s.find('class="article-head"')
    print('=====', f)
    print(s[i-40:i+1100])
    print()
