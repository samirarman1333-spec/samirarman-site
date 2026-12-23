import io, re

for f in ('docs/index.html', 'docs/ar/index.html', 'docs/ea/index.html', 'docs/request/index.html'):
    h = io.open(f, encoding='utf-8').read()
    checks = {
        'thirty-five': len(re.findall(r'(?i)thirty-five', h)),
        'MQL4 and MT5': len(re.findall(r'MQL4 and MT5|MQL4 و MT5', h)),
        'open source in': len(re.findall(r'(?i)open source in', h)),
        'stays open source': len(re.findall(r'(?i)stays open source', h)),
        'Full source in': len(re.findall(r'Full source in, full source out', h)),
        '50% up front': len(re.findall(r'50% up front', h)),
        '35+': len(re.findall(r'35\+', h)),
        'MQL4 and MQL5': len(re.findall(r'MQL4 and MQL5|MQL4 و MQL5', h)),
    }
    print(f, {k: v for k, v in checks.items() if v})
