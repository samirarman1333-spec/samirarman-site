import io
p = 'assets/design/pages/page.css'
s = io.open(p, encoding='utf-8').read()
old = "  .ea-one .video-title { inset-inline-start: 16px; bottom: 42px; font-size: var(--t-20); }"
new = ("  .ea-one .video-title { display: none; }\n"
       "  .ea-one .video-label { bottom: 16px; }")
assert s.count(old) == 1
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8').write(s)
print('phone: overlay title hidden, thumbnail carries the name')
