import io

for p in ('assets/design/pages/page.css', 'assets/design/pages/index.css'):
    s = io.open(p, encoding='utf-8').read()
    old = ".site-foot .foot-contact { margin: 0 0 10px; font-size: var(--t-14); }"
    new = (".site-foot .foot-contact { margin: 0 0 10px; font-size: var(--t-14);\n"
           "  text-transform: none; letter-spacing: 0; }")
    assert s.count(old) == 1, p
    s = s.replace(old, new)
    io.open(p, 'w', encoding='utf-8').write(s)
    print('fixed', p)
