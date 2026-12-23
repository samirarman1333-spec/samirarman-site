import io

for p in ('assets/design/pages/index.css', 'assets/design/pages/page.css'):
    s = io.open(p, encoding='utf-8').read()
    s = s.replace('.mql5-link a { font-family: var(--sans); font-size: var(--t-15); letter-spacing: .01em;\n  color: var(--ink); text-decoration: none; border-bottom: 1px solid var(--accent); padding-bottom: 2px; }',
                  '.mql5-link a { font-size: var(--t-15); letter-spacing: .01em;\n  color: var(--ink); text-decoration: none; border-bottom: 1px solid var(--brass); padding-bottom: 2px; }')
    s = s.replace('.mql5-link a:hover, .mql5-link a:focus-visible { color: var(--accent); }',
                  '.mql5-link a:hover, .mql5-link a:focus-visible { color: var(--brass); border-bottom-color: var(--ink); }')
    io.open(p, 'w', encoding='utf-8').write(s)
    print(p, 'accent left:', s.count('var(--accent)'), '| brass:', s.count('var(--brass)'))
