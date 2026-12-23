import io, json, ast

# --- the pilot short descriptions, written from each listing -----------------
short = {
    'arman-gold-sniper': {
        'en': ("Arman Gold Sniper trades gold against the dollar on MetaTrader 4. It reads the direction "
               "with SuperTrend and ATR, lets an ADX filter reject weak signals, and uses Bollinger Bands to "
               "decide whether the price is in the right place to enter. Every trade carries a stop and a "
               "target sized to the volatility of that moment, lot size can follow your balance "
               "automatically, and a panel on the chart shows your balance, the EA's own profit and the "
               "current spread. It runs on M5."),
        'ar': ("يتداول Arman Gold Sniper الذهب مقابل الدولار على MetaTrader 4. يقرأ الاتجاه من SuperTrend مع "
               "ATR، ويترك فلتر ADX يرفض الإشارات الضعيفة، ثم يستخدم Bollinger Bands ليحكم إن كان السعر في "
               "موضع دخول مناسب. كل صفقة تحمل وقفًا وهدفًا بحجم تقلّب السوق في تلك اللحظة، ويمكن أن يتبع حجم "
               "اللوت رصيدك تلقائيًا، وتُظهر لوحة على الشارت رصيدك وربح المستشار والسبريد الحالي. ويعمل على "
               "إطار M5."),
    },
}
io.open('data/eas-short.json', 'w', encoding='utf-8').write(json.dumps(short, ensure_ascii=False, indent=2) + '\n')

# --- the builder ------------------------------------------------------------
p = 'build.py'
s = io.open(p, encoding='utf-8').read()

if 'def build_ea_v4' not in s:
    anchor = 'def build_strategies_v2(lang, depth):'
    assert s.count(anchor) == 1
    builder = '''
PILOT_EA = {'arman-gold-sniper'}
EAS_SHORT = json.load(open(os.path.join(ROOT, 'data/eas-short.json'), encoding='utf-8'))


def ea_cover(slug):
    """The cover image for a product, or None. The approved artwork lands in
    assets/img/cover/; until it does, the catalogue plate stands in, and if
    neither exists the page simply has no image rather than a dead frame."""
    for rel_path in ('assets/img/cover/%s.webp' % slug, 'assets/img/plate/%s.webp' % slug):
        if os.path.exists(os.path.join(ROOT, 'docs', rel_path)):
            return rel_path
    return None


def build_ea_v4(lang, depth, ea):
    """Four things and nothing else: cover, short description, the MQL5 link, the video."""
    _wire_tpl()
    lab = nav_labels(lang)
    slug = ea['slug']
    name = ea['name']
    url = esc(ea['url'])
    text = EAS_SHORT.get(slug, {}).get(lang) or t({'en': ea['blurb_en'], 'ar': ea['blurb_ar']}, lang)
    page_title = name + ' — ' + SITE['brand']['name']
    if lang == 'ar':
        page_title = name + ' — مستشار ميتاتريدر من ' + SITE['brand']['name']

    cover = ea_cover(slug)
    if cover:
        cover_html = ('<a class="ea-cover" href="%s" target="_blank" rel="noopener noreferrer" '
                      'aria-label="%s">\\n  <img src="%s" alt="%s" width="1280" height="800" '
                      'decoding="async">\\n</a>' % (url, esc(name), asset(cover, depth), esc(name)))
    else:
        cover_html = ''

    vid = VIDEOS.get(slug)
    video_html = ''
    if vid:
        play = {'en': 'Play the video', 'ar': 'شغّل الفيديو'}[lang]
        video_html = ('<div class="ea-video">\\n  <button class="video-facade" type="button" '
                      'data-video="%s" aria-label="%s: %s">\\n'
                      '    <img src="%s" alt="" width="1280" height="720" loading="lazy" decoding="async">\\n'
                      '    <span class="video-play" aria-hidden="true"></span>\\n'
                      '    <span class="video-label">%s</span>\\n  </button>\\n</div>'
                      % (vid, esc(play), esc(name), asset('assets/img/ea-video/%s.webp' % slug, depth), esc(play)))

    return (head(lang, depth, page_title, text, 'page-ea-one',
                 path=prefix(lang) + 'ea/%s/index.html' % slug,
                 ld=ld_crumb([(SITE['brand']['name'], page_url(prefix(lang))),
                              (lab['eas'], page_url(prefix(lang) + 'ea/')), (name, None)]))
            + tpl.header(lang, depth, 'eas', 'ea/%s/index.html' % slug, lab)
            + '<main>' + SPRITE + '<div class="wrap ea-one">'
            + tpl.crumb(lang, depth, [(lab['eas'], href(lang, 'ea/', depth)), (name, None)])
            + cover_html
            + '<h1 class="ea-h1">' + esc(name) + '</h1>'
            + '<p class="ea-lede">' + esc(text) + '</p>'
            + '<p class="ea-mql5"><a href="' + url + '" target="_blank" rel="noopener noreferrer">'
            + {'en': 'See it on MQL5', 'ar': 'شاهده على MQL5'}[lang] + ' →</a></p>'
            + video_html
            + '</div></main>'
            + script(lang, depth, 'video.js')
            + tpl.footer(lang, depth, lab))


'''
    s = s.replace(anchor, builder.lstrip('\n') + anchor)

# --- wire the pilot ---------------------------------------------------------
old_call = "written.append(write(full, build_ea_v2(lang, full.count('/'), ea)))"
new_call = ("written.append(write(full, (build_ea_v4 if ea['slug'] in PILOT_EA else build_ea_v2)"
                "(lang, full.count('/'), ea)))")
assert s.count(old_call) == 1, s.count(old_call)
s = s.replace(old_call, new_call)

io.open(p, 'w', encoding='utf-8').write(s)
ast.parse(s)
print('build.py patched and parses')
