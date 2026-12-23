import io
s = io.open('docs/ar/index.html', encoding='utf-8').read()
i = s.find('ملف الكود (')
print(s[i-60:i+420])
print('---- sample prices/usd')
for key in ('US$', 'MQ4', 'MT5'):
    j = s.find(key)
    if j > 0:
        print(key, '->', s[max(0, j-90):j+90].replace('\n', ' '))
