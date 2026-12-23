import io
p = 'build.py'
s = io.open(p, encoding='utf-8').read()

old = """    cover = ea_cover(ea)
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
new = """    cover = ea_cover(ea)
    cover_html = ''
    tag_html = ''
    if cover:
        blend = ' ea-cover--blend' if slug in WHITE_GROUND else ''
        cover_html = ('<div class="ea-cover%s"><a href="%s" target="_blank" rel="noopener noreferrer" '
                      'aria-label="%s"><img src="%s" alt="%s" width="800" height="800" '
                      'decoding="async"></a></div>' % (blend, url, esc(name), asset(cover, depth), esc(name)))
    # the platform tag belongs to the product, not to the picture: forex-safety's
    # cover is on hold, but its MT4 tag still shows, so the tag map stays 26 of 35
    if slug not in TAGLESS:
        plat = ea['platform']
        tag_html = ('<div class="ea-plat"><span class="tag%s">%s</span></div>'
                    % (' tag-mt5' if plat == 'MT5' else '', esc(plat)))
"""
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8').write(s)

import ast
ast.parse(s)
print('patched and parses')
