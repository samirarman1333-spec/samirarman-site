import io

for f in ('docs/ar/index.html', 'docs/ar/request/index.html', 'docs/ar/ea/index.html'):
    h = io.open(f, encoding='utf-8').read()
    print(f, {
        'more-than-35': h.count('أكثر من 35'),
        'fifty-up-front': h.count('50% مقدمًا'),
        'full-source': h.count('الكود كاملًا'),
        'thirty-five-word': h.count('خمسة وثلاثون'),
        'open-source-phrase': h.count('مفتوح المصدر'),
        'mql4-and-mt5': h.count('MQL4 و MT5'),
    })
