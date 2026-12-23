"""Page templates on the designer's components.

Markup patterns come from the designer's pages/ templates and the class names
from their page.css. Nothing here invents a component: if a pattern is missing
from the spec, it is missing on purpose and this file does not add it.
"""
import html

# filled in by build.py before rendering
SITE = None
EAS = None
STRATS = None
SPRITE = ''
tg_link = None
href = None
asset = None
rel = None
esc = None
t = None
prefix = None


def crumb(lang, depth, trail):
    """trail: [(label, href_or_None)] — the last one is where you are."""
    out = []
    for i, (label, link) in enumerate(trail):
        if link:
            out.append('<a href="%s">%s</a>' % (link, esc(label)))
        else:
            out.append('<span class="here">%s</span>' % esc(label))
        if i < len(trail) - 1:
            out.append('<span class="sep">/</span>')
    return '<p class="crumb">%s</p>' % ''.join(out)


def header(lang, depth, current, page, labels):
    """Site head: brand, three nav links, and the details menu for phones.
    Every menu link is a page change, so the panel is gone with the page."""
    other = 'ar' if lang == 'en' else 'en'
    nav_items = [
        ('eas', labels['eas'], href(lang, 'ea/', depth)),
        ('strategies', labels['strategies'], href(lang, 'strategies/', depth)),
        ('request', labels['request'], href(lang, 'request/', depth)),
    ]
    nav = ''.join(
        '<a href="%s"%s>%s</a>' % (u, ' aria-current="page"' if k == current else '', esc(l))
        for k, l, u in nav_items)
    menu = ''.join('<a href="%s"%s>%s</a>' % (u, ' aria-current="page"' if k == current else '', esc(l))
                   for k, l, u in nav_items)
    lang_label = SITE['langs'][other]['name']
    lang_url = rel(depth) + prefix(other) + page
    return f'''<header class="site-head"><div class="wrap">
  <a class="brand" href="{href(lang, '', depth)}"><span class="brand-name">{esc(SITE['brand']['name'])}</span><span class="brand-mark">MQL4 · MQL5</span></a>
  <nav class="nav">{nav}<a href="{lang_url}" lang="{other}" dir="{SITE['langs'][other]['dir']}" hreflang="{other}">{esc(lang_label)}</a></nav>
  <details class="menu"><summary>{'Menu' if lang == 'en' else 'القائمة'}</summary><div class="menu-panel">{menu}<a href="{lang_url}" lang="{other}" dir="{SITE['langs'][other]['dir']}">{esc(lang_label)}</a></div></details>
</div></header>'''


def footer(lang, depth, labels):
    f = SITE['footer']
    return f'''<footer class="site-foot"><div class="wrap">
  <span>{esc(t(f['rights'], lang))}</span>
  <span>{esc(t(f['note'], lang))}</span>
</div></footer>'''


def video_plate(lang, depth, st):
    v = st['video']
    poster = asset(v['poster'], depth)
    kicker = {'en': 'Video', 'ar': 'فيديو'}[lang]
    sub = t(v['caption'], lang)
    return f'''<a class="video-plate" href="https://www.youtube-nocookie.com/embed/{v['id']}?autoplay=1&rel=0&modestbranding=1" data-video="{v['id']}" aria-label="{esc(t(v['title'], lang))}">
  <div class="vp-top"><span class="vp-play"><svg width="18" height="18" aria-hidden="true"><use href="#i-play"/></svg></span><span class="vp-kicker">{esc(kicker)}</span></div>
  <h3 class="vp-title">{esc(t(v['title'], lang))}</h3>
  <p class="vp-sub">{esc(sub)}</p>
  <div class="vp-foot"><span>{'Samir Arman' if lang == 'en' else 'سمير أرمان'}</span><span>{'YouTube · loads on press' if lang == 'en' else 'يوتيوب · يُحمّل عند الضغط'}</span></div>
</a>'''


def figure(no, src, portrait, alt, caption, prov, wide=True, pan=False):
    """A figure plate. The diagram is an <img> so the browser can defer it:
    inline SVG would be 300 KB of HTML that cannot be lazily loaded.
    Portrait wins below 760px, per the designer."""
    frame_cls = 'fig-frame' + (' pan' if pan else '')
    source = ''
    if portrait:
        source = '<source media="(max-width:760px)" srcset="%s" type="image/webp">' % portrait
    return f'''<div class="fig">
  <div class="{frame_cls}">
    <picture>{source}<img src="{src}" width="1152" height="648" loading="lazy" decoding="async" alt="{esc(alt)}"></picture>
  </div>
  <figcaption class="fig-cap"><span class="fig-no">FIG. {no}</span><span>{esc(caption)}<span class="prov">{esc(prov)}</span></span></figcaption>
</div>'''
