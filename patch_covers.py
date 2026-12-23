import io, ast

p = 'build.py'
s = io.open(p, encoding='utf-8').read()

# ---------------------------------------------------------------- constants
anchor = "EAS_REVIEWS = json.load(open(os.path.join(ROOT, 'data/eas-reviews.json'), encoding='utf-8'))"
assert s.count(anchor) == 1
s = s.replace(anchor, anchor + """

# Nine products whose own artwork already carries MT4 or MT5, so the page adds no
# tag under the cover: a second badge would only repeat what the logo says.
TAGLESS = {
    'arman-flying-martingale', 'arman-gold-sniper', 'arman-gold-sniper-mt5',
    'gold-hedging-ea', 'gold-martingale-smart-ea', 'gold-synergy-pro',
    'golden-gap-zone-recovery', 'market-pressure-sensor-pro', 'hedging-forex-ea1-mt5-ar',
}
# Logos drawn on a white ground, which would read as a lighter rectangle on the
# paper. Multiply lets the white take the paper's colour and leaves the artwork.
WHITE_GROUND = set(json.load(open(os.path.join(ROOT, 'data/cover-white-ground.json'), encoding='utf-8')))""")

# ---------------------------------------------------------------- EA page cover + tag
old_cover = """    cover = ea_cover(ea)
    if cover:
        cover_html = ('<a class="ea-cover" href="%s" target="_blank" rel="noopener noreferrer" '
                      'aria-label="%s">\\n  <img src="%s" alt="%s" width="1280" height="800" '
                      'decoding="async">\\n</a>' % (url, esc(name), asset(cover, depth), esc(name)))
    else:
        cover_html = ''
"""
new_cover = """    cover = ea_cover(ea)
    cover_html = ''
    tag_html = ''
    if cover:
        blend = ' ea-cover--blend' if slug in WHITE_GROUND else ''
        cover_html = ('<div class="ea-cover%s"><a href="%s" target="_blank" rel="noopener noreferrer" '
                      'aria-label="%s"><img src="%s" alt="%s" width="800" height="800" '
                      'decoding="async"></a></div>' % (blend, url, esc(name), asset(cover, depth), esc(name)))
        if slug not in TAGLESS:
            plat = ea['platform']
            tag_html = ('<div class="ea-plat"><span class="tag%s">%s</span></div>'
                        % (' tag-mt5' if plat == 'MT5' else '', esc(plat)))
"""
assert s.count(old_cover) == 1
s = s.replace(old_cover, new_cover)

old_flow = """            + cover_html
            + '<h1 class="ea-h1">'"""
new_flow = """            + cover_html
            + tag_html
            + '<h1 class="ea-h1">'"""
assert s.count(old_flow) == 1
s = s.replace(old_flow, new_flow)

# ---------------------------------------------------------------- cards
old_art = "    art = asset('assets/img/plate/%s.webp' % ea['slug'], depth)"
assert s.count(old_art) == 2
s = s.replace(old_art, "    cover = ea_cover(ea)\n    art = asset('assets/img/plate/%s.webp' % ea['slug'], depth)")

old_plate = """  <div class="plate">{flag}<img src="{art}" alt="" width="640" height="480" loading="lazy" decoding="async"></div>"""
new_plate = """  {art_html}"""
assert s.count(old_plate) == 2
s = s.replace(old_plate, new_plate)

old_tag = """    <span class="{tag_cls}">{plat}</span>"""
assert s.count(old_tag) == 2
s = s.replace(old_tag, """    {tag_html}""")

old_flag = """    flag = f'<span class="pick-flag">{"Pick" if lang == "en" else "اختيار"}</span>' if pick else ''
"""
new_flag = old_flag + """    if cover:
        art_html = ('<div class="plate plate-cover%s">%s<img src="%s" alt="" width="800" height="800" '
                    'loading="lazy" decoding="async"></div>'
                    % (' blend' if ea['slug'] in WHITE_GROUND else '', flag, asset(cover, depth)))
    else:
        art_html = ('<div class="plate">%s<img src="%s" alt="" width="640" height="480" '
                    'loading="lazy" decoding="async"></div>' % (flag, art))
    tag_html = ('<span class="%s">%s</span>' % (tag_cls, plat)
                if (not cover or ea['slug'] not in TAGLESS) else '')
"""
assert s.count(old_flag) == 2
s = s.replace(old_flag, new_flag)

io.open(p, 'w', encoding='utf-8').write(s)
ast.parse(s)
print('build.py patched: cover + tag on pages and cards')
