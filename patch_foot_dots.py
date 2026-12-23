import io, ast

# footer: separators become spacing, so a wrapped line never starts with a stray dot
p = 'tpl.py'
s = io.open(p, encoding='utf-8').read()
old = """  <p class="foot-contact"><a href="mailto:{email}">{email}</a><span class="dot">·</span><a href="{SITE['links']['telegram_personal']}" rel="noopener" target="_blank">Telegram</a><span class="dot">·</span><a href="{SITE['links']['youtube']}" rel="noopener" target="_blank">YouTube</a></p>"""
new = """  <p class="foot-contact"><a href="mailto:{email}">{email}</a><a href="{SITE['links']['telegram_personal']}" rel="noopener" target="_blank">Telegram</a><a href="{SITE['links']['youtube']}" rel="noopener" target="_blank">YouTube</a></p>"""
assert s.count(old) == 1
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8').write(s)
ast.parse(s)
print('footer dots removed')

for p in ('assets/design/pages/page.css', 'assets/design/pages/index.css'):
    c = io.open(p, encoding='utf-8').read()
    old_rule = ".site-foot .foot-contact { flex: 1 1 100%; display: flex; flex-wrap: wrap; align-items: baseline;\n  min-width: 0; }"
    new_rule = ".site-foot .foot-contact { flex: 1 1 100%; display: flex; flex-wrap: wrap; align-items: baseline;\n  gap: 6px 18px; min-width: 0; }"
    if old_rule in c:
        c = c.replace(old_rule, new_rule)
        io.open(p, 'w', encoding='utf-8').write(c)
        print('gap added in', p)
