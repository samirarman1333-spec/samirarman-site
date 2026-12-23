import io, re

p = 'build.py'
s = io.open(p, encoding='utf-8').read()

seller = 'https://www.mql5.com/en/users/arman1333/seller'

# 1. a constant next to the other links
if 'MQL5_SELLER' not in s:
    anchor = "def tg_link(text):"
    const = ("MQL5_SELLER = '%s'\n\n" % seller)
    assert s.count(anchor) == 1
    s = s.replace(anchor, const + anchor)

# 2. home page: under the standfirst, above the first section
home_anchor = "+ tpl.article_head(lang, depth, [(SITE['brand']['name'], None)], t(h['title'], lang), t(h['lede'], lang), facts)"
assert s.count(home_anchor) == 1, s.count(home_anchor)
home_link = home_anchor + ("\n            + '<p class=\"mql5-link\"><a href=\"' + MQL5_SELLER + '\" rel=\"noopener\" target=\"_blank\">'\n"
                           "            + {'en': 'See the products on MQL5', 'ar': 'اطّلع على المستشارات على MQL5'}[lang] + ' →</a></p>'")
s = s.replace(home_anchor, home_link)

# 3. every EA page: under the standfirst and the spec table
ea_anchor = "+ tpl.article_head(lang, depth, [(lab['eas'], href(lang, 'ea/', depth)), (name, None)],\n                               name, blurb, '', spec)"
assert s.count(ea_anchor) == 1, s.count(ea_anchor)
ea_link = ea_anchor + ("\n            + '<p class=\"mql5-link\"><a href=\"' + esc(ea['url']) + '\" rel=\"noopener\" target=\"_blank\">'\n"
                       "            + {'en': 'See it on MQL5', 'ar': 'شاهده على MQL5'}[lang] + ' →</a></p>'")
s = s.replace(ea_anchor, ea_link)

io.open(p, 'w', encoding='utf-8').write(s)
import ast
ast.parse(s)
print('build.py patched and parses')
print('MQL5_SELLER uses:', s.count('MQL5_SELLER'))
print('mql5-link uses:', s.count('mql5-link'))
