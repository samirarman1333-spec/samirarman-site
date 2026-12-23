import io, ast

p = 'build.py'
s = io.open(p, encoding='utf-8').read()

# the ten he named, in his order
featured = '''
# The ten he chose for the top of the catalogue, in his order.
FEATURED_ORDER = [
    'hedging-forex-ea1',
    'hedging-forex-ea4',
    'the-king-hedging-forex',
    'ninja-forex-ea',
    'forex-safety',
    'golden-gap-zone-recovery',
    'smart-hedging-armor-mt5',
    'hedging-forex-ea1-mt5-ar',
    'arman-flying-ea-x3',
    'gold-gap-trading-ea',
]


def featured_eas():
    by_slug = {e['slug']: e for e in EAS}
    out = [by_slug[s] for s in FEATURED_ORDER if s in by_slug]
    return out, [e for e in EAS if e['slug'] not in FEATURED_ORDER]


def ea_card(lang, depth, ea, small=False):
    """One product in the home page lists: the name, the platform, and the line that
    says what it does, linking to its own page."""
    name = ea['name']
    blurb = t({'en': ea['blurb_en'], 'ar': ea['blurb_ar']}, lang)
    cls = 'ea-card' + (' ea-card--small' if small else '')
    return ('<a class="%s" href="%s"><span class="ea-plat">%s</span>'
            '<span class="ea-name">%s</span><span class="ea-blurb">%s</span></a>'
            % (cls, href(lang, 'ea/%s/' % ea['slug'], depth), esc(ea['platform']), esc(name), esc(blurb)))


'''

anchor = "def build_home_v2(lang, depth):"
assert s.count(anchor) == 1
s = s.replace(anchor, featured.lstrip('\n') + anchor)

old_tail = """            + '<section class="section" id="how">' + tpl.head_block(t(SITE['how']['title'], lang), t(SITE['how']['title'], lang), t(SITE['how']['lede'], lang)) + tpl.steps_list(how) + '</section>'
            + '<section class="section" id="questions">' + tpl.head_block(t(SITE['questions']['title'], lang), t(SITE['questions']['title'], lang)) + '<div class="prose">' + faq + '</div></section>'
            + '<section class="section" id="contact">' + tpl.head_block(t(c['title'], lang), t(c['title'], lang), t(c['lede'], lang))
            + '<div class="prose"><h3>' + esc(t(c['tg_title'], lang)) + '</h3>' + tg
            + '<p>' + {'en': 'Or by email: ', 'ar': 'أو بالبريد: '}[lang]
            + '<a href="mailto:' + SITE['links']['email'] + '">' + SITE['links']['email'] + '</a></p>'
            + '<h3>' + esc(t(c['pay_title'], lang)) + '</h3><p>' + esc(t(c['pay_lede'], lang)) + '</p><p>' + esc(' · '.join(c['pay_methods'])) + '</p>'
            + '<h3>' + esc(t(br['title'], lang)) + '</h3><p>' + esc(t(br['body'], lang)) + '</p>'
            + '<p><a href="' + esc(SITE['links']['broker_affiliate']) + '" rel="noopener sponsored" target="_blank">' + esc(t(br['cta'], lang)) + ' · Exness ↗</a></p>'
            + '<p><small>' + esc(t(br['disclosure'], lang)) + '</small></p>'
            + '<h3>' + esc(t(SITE['about']['title'], lang)) + '</h3><p>' + esc(t(SITE['about']['body'], lang)) + '</p></div></section>'
            + '<section class="section">' + cta + tpl.next_nav([(lab['strategies'], href(lang, 'strategies/', depth), lab['strategies']),
                                                                 (lab['eas'], href(lang, 'ea/', depth), lab['eas'])]) + '</section>'"""

new_tail = """            + '<section class="section" id="eas">' + tpl.head_block(t(picks_head, lang), t(picks_head, lang), t(picks_lede, lang)) + picks_grid + '</section>'
            + '<section class="section" id="more">' + tpl.head_block(t(rest_head, lang), t(rest_head, lang), t(rest_lede, lang)) + rest_list + '</section>'
            + '<section class="section" id="broker">' + tpl.head_block(t(br['title'], lang), t(br['title'], lang), t(br['body'], lang))
            + '<div class="prose"><p><a href="' + esc(SITE['links']['broker_affiliate']) + '" rel="noopener sponsored" target="_blank">' + esc(t(br['cta'], lang)) + ' · Exness ↗</a></p>'
            + '<p><small>' + esc(t(br['disclosure'], lang)) + '</small></p></div></section>'
            + '<section class="section" id="how">' + tpl.head_block(t(SITE['how']['title'], lang), t(SITE['how']['title'], lang), t(SITE['how']['lede'], lang)) + tpl.steps_list(how) + '</section>'
            + '<section class="section" id="about">' + tpl.head_block(t(SITE['about']['title'], lang), t(SITE['about']['title'], lang)) + '<div class="prose"><p>' + esc(t(SITE['about']['body'], lang)) + '</p></div></section>'
            + '<section class="section" id="questions">' + tpl.head_block(t(SITE['questions']['title'], lang), t(SITE['questions']['title'], lang)) + '<div class="prose">' + faq + '</div></section>'
            + '<section class="section" id="request">' + cta + tpl.next_nav([(lab['strategies'], href(lang, 'strategies/', depth), lab['strategies']),
                                                                 (lab['eas'], href(lang, 'ea/', depth), lab['eas'])]) + '</section>'
            + '<section class="section" id="contact">' + tpl.head_block(t(c['title'], lang), t(c['title'], lang), t(c['lede'], lang))
            + '<div class="prose"><h3>' + esc(t(c['tg_title'], lang)) + '</h3>' + tg
            + '<p>' + {'en': 'Or by email: ', 'ar': 'أو بالبريد: '}[lang]
            + '<a href="mailto:' + SITE['links']['email'] + '">' + SITE['links']['email'] + '</a></p>'
            + '<h3>' + esc(t(c['pay_title'], lang)) + '</h3><p>' + esc(t(c['pay_lede'], lang)) + '</p><p>' + esc(' · '.join(c['pay_methods'])) + '</p>'
            + '</div></section>'"""
assert s.count(old_tail) == 1
s = s.replace(old_tail, new_tail)

# the lists themselves, built just before the return
old_marker = """    cta = tpl.cta_block({'en': 'The request', 'ar': 'الطلب'}[lang], t(SITE['cta'], lang),"""
new_marker = """    feat, rest = featured_eas()
    picks_head = {'en': 'My expert advisors', 'ar': 'مستشاراتي'}
    picks_lede = {'en': 'Ten I would start with. Every one is sold on the MQL5 Market, and most can be rented by the month before you buy.',
                  'ar': 'عشرة أبدأ بها. كلها تُباع على سوق MQL5، وأكثرها يمكن استئجاره شهريًا قبل الشراء.'}
    rest_head = {'en': 'The rest of my EAs', 'ar': 'بقية مستشاراتي'}
    rest_lede = {'en': 'The other %d, in the catalogue with the filters and the search.' % len(rest),
                 'ar': 'الـ%d الباقية، في الكتالوج مع الفلاتر والبحث.' % len(rest)}
    picks_grid = '<div class="ea-grid">' + ''.join(ea_card(lang, depth, e) for e in feat) + '</div>'
    rest_list = '<div class="ea-more">' + ''.join(ea_card(lang, depth, e, small=True) for e in rest) + '</div>'
    cta = tpl.cta_block({'en': 'The request', 'ar': 'الطلب'}[lang], t(SITE['cta'], lang),"""
assert s.count(old_marker) == 1
s = s.replace(old_marker, new_marker)

io.open(p, 'w', encoding='utf-8').write(s)
ast.parse(s)
print('home restructured')
