import io, re
s = io.open('docs/ar/index.html', encoding='utf-8').read()
# visible FAQ block: after the questions section start
i = s.find('id="questions"')
seg = s[i:i+2500]
print(seg[:2200])
