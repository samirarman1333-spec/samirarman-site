import io

p = 'assets/design/pages/page.css'
s = io.open(p, encoding='utf-8').read()

anchor = """.site-head .wrap { display: flex; align-items: center; justify-content: space-between;
  height: 64px; gap: 24px; }"""
assert s.count(anchor) == 1
add = anchor + """
/* an anchor jump lands clear of the sticky header instead of behind it */
[id] { scroll-margin-top: 88px; }
@media (max-width: 760px) { [id] { scroll-margin-top: 78px; } }"""
s = s.replace(anchor, add)
io.open(p, 'w', encoding='utf-8').write(s)
print('scroll-margin-top added')
