import io, ast, json, re

# ---------------------------------------------------------------- 1. straight apostrophe
p = 'data/legal/en/refund.md'
s = io.open(p, encoding='utf-8').read()
s = s.replace('If I don\u2019t hear from you', "If I don't hear from you")
io.open(p, 'w', encoding='utf-8').write(s)

p = 'fill_legal.py'
s = io.open(p, encoding='utf-8').read()
s = s.replace("'If I don\\u2019t hear from you", "'If I don't hear from you")
io.open(p, 'w', encoding='utf-8').write(s)

# ---------------------------------------------------------------- 2. footer labels
p = 'data/site.json'
d = json.load(open(p, encoding='utf-8'))
d['footer']['legal'] = {
    'privacy': {'en': 'Privacy', 'ar': 'الخصوصية'},
    'terms': {'en': 'Terms', 'ar': 'الشروط'},
    'refund': {'en': 'Refunds', 'ar': 'الاسترداد'},
    'risk': {'en': 'Trading risk', 'ar': 'المخاطر'},
}
json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
open(p, 'a', encoding='utf-8').write('\n')

# ---------------------------------------------------------------- 3. footer markup
p = 'tpl.py'
s = io.open(p, encoding='utf-8').read()
old = """  <p class="foot-contact"><a href="mailto:{email}">{email}</a><a href="{SITE['links']['telegram_personal']}" rel="noopener" target="_blank">Telegram</a><a href="{SITE['links']['youtube']}" rel="noopener" target="_blank">YouTube</a></p>
  <span>{esc(t(f['rights'], lang))}</span>"""
new = """  <p class="foot-contact"><a href="mailto:{email}">{email}</a><a href="{SITE['links']['telegram_personal']}" rel="noopener" target="_blank">Telegram</a><a href="{SITE['links']['youtube']}" rel="noopener" target="_blank">YouTube</a></p>
  <p class="foot-legal">{legal}</p>
  <span>{esc(t(f['rights'], lang))}</span>"""
assert s.count(old) == 1
s = s.replace(old, new)
old2 = """def footer(lang, depth, labels):
    f = SITE['footer']
    email = SITE['links']['email']"""
new2 = """def footer(lang, depth, labels):
    f = SITE['footer']
    email = SITE['links']['email']
    legal = ''.join('<a href="%s">%s</a>' % (href(lang, '%s/' % k, depth), esc(t(v, lang)))
                    for k, v in f['legal'].items())"""
assert s.count(old2) == 1
s = s.replace(old2, new2)
io.open(p, 'w', encoding='utf-8').write(s)
ast.parse(s)

# ---------------------------------------------------------------- 4. page.css
p = 'assets/design/pages/page.css'
s = io.open(p, encoding='utf-8').read()
anchor = ".site-foot .foot-contact a:hover, .site-foot .foot-contact a:focus-visible { color: var(--brass); }"
assert s.count(anchor) == 1
s = s.replace(anchor, anchor + """
.site-foot .foot-legal { flex: 1 1 100%; display: flex; flex-wrap: wrap; gap: 6px 18px;
  margin: 0 0 12px; font-size: var(--t-13); }
.site-foot .foot-legal a { color: var(--ink-2); text-decoration: none;
  border-bottom: 1px solid var(--rule-strong); }
.site-foot .foot-legal a:hover, .site-foot .foot-legal a:focus-visible { color: var(--brass); }

/* --- legal pages ------------------------------------------------------ */
.legal { max-width: var(--measure); margin: 0 auto; padding-top: 8px; }
.legal h2 { font-family: var(--sans); font-size: var(--t-17); font-weight: 600;
  letter-spacing: 0; color: var(--ink); margin: 40px 0 14px; }
.legal h2:first-child { margin-top: 0; }
.legal p, .legal li { font-size: var(--t-15); line-height: 1.68; color: var(--ink-2); }
.legal p { margin: 0 0 18px; }
.legal ul, .legal ol { margin: 0 0 22px; padding-inline-start: 20px; }
.legal li { margin: 0 0 10px; }
.legal li::marker { color: var(--brass); }
.legal a { color: var(--ink); text-decoration: none; border-bottom: 1px solid var(--rule-strong); }
.legal a:hover, .legal a:focus-visible { color: var(--brass); }
.legal strong { color: var(--ink); font-weight: 600; }""")
io.open(p, 'w', encoding='utf-8').write(s)

print('footer, labels and legal css in place')
