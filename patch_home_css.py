import io, ast

css = """
/* --- the two product lists on the home page ------------------------------
   Ten he chose, above the rest: the same card in two sizes, so the top of the
   page reads as a collection and the rest as an index. */
.ea-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 18px; }
.ea-card { display: block; text-decoration: none; color: var(--ink); background: var(--paper);
  border: 1px solid var(--rule); border-radius: var(--r-md); padding: 18px 18px 20px; }
.ea-card:hover, .ea-card:focus-visible { border-color: var(--brass); }
.ea-plat { display: inline-block; font-family: var(--mono); font-size: var(--t-11);
  letter-spacing: .1em; text-transform: uppercase; color: var(--brass); }
.ea-name { display: block; font-family: var(--serif); font-size: var(--t-24); line-height: 1.14;
  letter-spacing: -.01em; margin: 10px 0 6px; }
.ea-blurb { display: block; color: var(--ink-2); font-size: var(--t-15); line-height: 1.45; }
.ea-more { display: grid; grid-template-columns: repeat(auto-fill, minmax(230px, 1fr)); gap: 0 26px; }
.ea-card--small { padding: 14px 0; border: 0; border-bottom: 1px solid var(--rule); border-radius: 0; }
.ea-card--small .ea-name { font-size: var(--t-17); margin: 6px 0 3px; }
.ea-card--small .ea-blurb { font-size: var(--t-13); color: var(--ink-3); }
"""
p = 'assets/design/pages/index.css'
s = io.open(p, encoding='utf-8').read()
if '.ea-grid' not in s:
    io.open(p, 'a', encoding='utf-8').write(css)
    print('css appended')

# the catalogue shows the same ten at the top, not four
p = 'build.py'
b = io.open(p, encoding='utf-8').read()
old = "    picks = [e for e in EAS if e['featured']]"
new = "    picks = featured_eas()[0] if 'featured_eas' in globals() else [e for e in EAS if e['featured']]"
if b.count(old) == 1:
    b = b.replace(old, new)
    print('catalogue picks -> the ten')
else:
    print('catalogue picks anchor count:', b.count(old))
io.open(p, 'w', encoding='utf-8').write(b)
ast.parse(b)
