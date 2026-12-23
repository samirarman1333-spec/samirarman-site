import io, json, ast

EMAIL = 'samirarman1333@gmail.com'

# ---------------------------------------------------------------- site.json
p = 'data/site.json'
d = json.load(io.open(p, encoding='utf-8'))
d['links']['email'] = EMAIL
io.open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
print('email added to links')

# ------------------------------------------------------------------- tpl.py
p = 'tpl.py'
s = io.open(p, encoding='utf-8').read()
old = """def footer(lang, depth, labels):
    f = SITE['footer']
    return f'''<footer class="site-foot"><div class="wrap">
  <span>{esc(t(f['rights'], lang))}</span>
  <span>{esc(t(f['note'], lang))}</span>
</div></footer>'''"""
new = """def footer(lang, depth, labels):
    f = SITE['footer']
    email = SITE['links']['email']
    return f'''<footer class="site-foot"><div class="wrap">
  <p class="foot-contact"><a href="mailto:{email}">{email}</a><span class="dot">·</span><a href="{SITE['links']['telegram_personal']}" rel="noopener" target="_blank">Telegram</a><span class="dot">·</span><a href="{SITE['links']['youtube']}" rel="noopener" target="_blank">YouTube</a></p>
  <span>{esc(t(f['rights'], lang))}</span>
  <span>{esc(t(f['note'], lang))}</span>
</div></footer>'''"""
assert s.count(old) == 1
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8').write(s)
ast.parse(s)
print('footer patched')

# ----------------------------------------------------------------- build.py
p = 'build.py'
b = io.open(p, encoding='utf-8').read()

# home: an email line beside the Telegram links
old_tg = """            + '<div class="prose"><h3>' + esc(t(c['tg_title'], lang)) + '</h3>' + tg"""
new_tg = """            + '<div class="prose"><h3>' + esc(t(c['tg_title'], lang)) + '</h3>' + tg
            + '<p>' + {'en': 'Or by email: ', 'ar': 'أو بالبريد: '}[lang]
            + '<a href="mailto:' + SITE['links']['email'] + '">' + SITE['links']['email'] + '</a></p>'"""
assert b.count(old_tg) == 1, b.count(old_tg)
b = b.replace(old_tg, new_tg)

# request page: say there are two ways in, and give both
old_req = """            + '<div class="req-body">' + tg + '</div></section>'"""
new_req = """            + '<div class="req-body"><p>' + {'en': 'Two ways in: Telegram below, or email to ', 'ar': 'طريقتان للإرسال: تيليجرام أدناه، أو بريد إلى '}[lang]
            + '<a href="mailto:' + SITE['links']['email'] + '">' + SITE['links']['email'] + '</a>' + {'en': '.', 'ar': '.'}[lang] + '</p>' + tg + '</div></section>'"""
assert b.count(old_req) == 1, b.count(old_req)
b = b.replace(old_req, new_req)

io.open(p, 'w', encoding='utf-8').write(b)
ast.parse(b)
print('home and request patched')

# --------------------------------------------------------------------- css
css = """
.site-foot .foot-contact { margin: 0 0 10px; font-size: var(--t-14); }
.site-foot .foot-contact a { color: var(--ink); text-decoration: none; border-bottom: 1px solid var(--rule-strong); }
.site-foot .foot-contact a:hover, .site-foot .foot-contact a:focus-visible { color: var(--brass); }
.site-foot .foot-contact .dot { margin: 0 10px; color: var(--ink-3); }
"""
for p in ('assets/design/pages/page.css', 'assets/design/pages/index.css'):
    s = io.open(p, encoding='utf-8').read()
    if '.foot-contact' not in s:
        io.open(p, 'a', encoding='utf-8').write(css)
        print('css appended to', p)
