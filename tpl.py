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
    """Site head: the six sections, each one a page of its own.

    Every item is a page change. No item is an anchor back into the home page:
    a section that has no page of its own does not appear here. The button is
    the same destination from every page."""
    other = 'ar' if lang == 'en' else 'en'
    L = {'strategies': {'en': 'Strategies', 'ar': 'الاستراتيجيات'},
         'eas': {'en': 'Expert advisors', 'ar': 'المستشارات'},
         'recommendations': {'en': 'Recommendations', 'ar': 'التوصيات'},
         'work': {'en': 'Work', 'ar': 'العمل'},
         'how': {'en': 'How it works', 'ar': 'كيف يعمل'},
         'calendar': {'en': 'Economic calendar', 'ar': 'التقويم الاقتصادي'},
         'questions': {'en': 'Questions', 'ar': 'أسئلة'}}
    PATH = {'strategies': 'strategies/', 'eas': 'ea/', 'work': 'work/',
            'recommendations': 'recommendations/',
            'how': 'how/', 'calendar': 'calendar/', 'questions': 'questions/'}
    # Recommendations is not in the nav: the section has not opened, so no page
    # advertises it. Its own page still exists at its own address.
    nav_items = [(k, L[k][lang], href(lang, PATH[k], depth)) for k in
                 ('strategies', 'eas', 'work', 'how', 'calendar', 'questions')]
    def links(extra=''):
        return ''.join('<a href="%s"%s>%s</a>' % (u, ' aria-current="page"' if k == current else '', esc(l))
                       for k, l, u in nav_items)
    cta_label = {'en': 'Send me the EA', 'ar': 'أرسل لي المستشار'}[lang]
    cta = href(lang, 'request/', depth)
    lang_label = SITE['langs'][other]['name']
    lang_url = rel(depth) + prefix(other) + page
    return f'''<header class="site-head"><div class="wrap head-in">
  <a class="brand" href="{href(lang, '', depth)}"><span class="brand-name">{esc(SITE['brand']['name'])}</span><span class="brand-role" dir="ltr">MQL4 / MQL5 developer</span></a>
  <nav class="nav" aria-label="Main">{links()}</nav>
  <div class="head-tools"><div class="lang" role="group" aria-label="Language"><span aria-current="true">{lang.upper()}</span><a href="{lang_url}" hreflang="{other}" lang="{other}">{other.upper()}</a></div><a class="btn btn-sm" href="{cta}">{esc(cta_label)}</a></div>
</div>
  <nav class="nav-mobile" aria-label="Sections">{links()}</nav>
</header>'''


def footer(lang, depth, labels=None):
    """The foot: one component for the whole site.

    Every link is a page of its own. Nothing points at a home-page anchor and
    nothing points at a page that does not exist: the price table, which lives
    only on the home page, is not linked from here for that reason."""
    f = SITE['footer']
    L = {'en': 'English', 'ar': 'العربية'}
    site = [('strategies/', {'en': 'Strategies', 'ar': 'الاستراتيجيات'}),
            ('ea/', {'en': 'Expert advisors', 'ar': 'المستشارات'}),
            ('work/', {'en': 'Work', 'ar': 'العمل'}),
            ('how/', {'en': 'How it works', 'ar': 'كيف يعمل'}),
            ('calendar/', {'en': 'Economic calendar', 'ar': 'التقويم الاقتصادي'}),
            ('questions/', {'en': 'Questions', 'ar': 'أسئلة'})]
    more = [('week/', {'en': 'The week', 'ar': 'الأسبوع'}),
            ('news/', {'en': 'News', 'ar': 'الأخبار'}),
            ('request/', {'en': 'Send me the EA', 'ar': 'أرسل لي المستشار'})]
    elsewhere = [('MQL5', SITE['links']['mql5']),
                 ('YouTube', SITE['links']['youtube']),
                 ('Telegram', SITE['links']['telegram_personal']),
                 ('Forex Factory', SITE['links']['forexfactory'])]
    def li_ext(pairs):
        return ''.join('<li><a href="%s" rel="noopener" target="_blank">%s</a></li>'
                       % (esc(u), esc(l)) for l, u in pairs)
    def li(pairs):
        return ''.join('<li><a href="%s"%s>%s</a></li>'
                       % (href(lang, p, depth) if not p.startswith('http') else p,
                          ' rel="noopener" target="_blank"' if p.startswith('http') else '',
                          esc(t(v, lang) if isinstance(v, dict) else v))
                       for p, v in pairs)
    legal = ''.join('<a href="%s">%s</a><span class="sep"> · </span>'
                    % (href(lang, '%s/' % k, depth), esc(t(v, lang)))
                    for k, v in f['legal'].items())
    email = SITE['links']['email']
    FILE = 'https://commons.wikimedia.org/wiki/File:King_Tut_Burial_Mask_(23785641449).jpg'
    LIC = 'https://creativecommons.org/licenses/by-sa/2.0/'
    credit = {'en': 'Photograph of the mask: <a href="%s" rel="noopener" target="_blank">King Tut Burial Mask</a> by Mark Fischer, <a href="%s" rel="noopener nofollow" target="_blank">CC BY-SA 2.0</a>, via Wikimedia Commons. The cropped and darkened copies on this site are offered under the same licence.' % (FILE, LIC),
              'ar': 'صورة القناع: <a href="%s" rel="noopener" target="_blank">King Tut Burial Mask</a> لـ Mark Fischer، برخصة <a href="%s" rel="noopener nofollow" target="_blank">CC BY-SA 2.0</a>، عبر ويكيميديا كومنز. والنسخ المقصوصة والمُعتّمة في هذا الموقع معروضة بالترخيص نفسه.' % (FILE, LIC)}[lang]
    return f'''<footer class="site-foot" id="site-foot"><div class="foot-in">
  <div><p class="foot-name">{esc(SITE['brand']['name'])}</p><p class="foot-tag">{esc(t(f['tagline'], lang))}</p></div>
  <div><h4>{esc(t(f['col_site'], lang))}</h4><ul>{li(site)}</ul></div>
  <div><h4>{'More' if lang == 'en' else 'المزيد'}</h4><ul>{li(more)}</ul></div>
  <div><h4>{esc(t(f['col_elsewhere'], lang))}</h4><ul>{li_ext(elsewhere)}</ul></div>
</div>
<p class="foot-credit">{credit}</p>
<div class="foot-base"><p style="margin:0">{legal}<a href="mailto:{email}">{esc(email)}</a>
  <button type="button" class="consent-open" id="consent-settings">{esc({'en': 'Cookies', 'ar': 'ملفات تعريف الارتباط'}[lang])}</button></p>
  <span>{esc(t(f['rights'], lang))}</span><span>{esc(t(f['note'], lang))}</span></div>
</footer>
<div class="consent" id="consent" hidden>
  <div class="wrap consent-inner">
    <p>{esc({'en': 'I would like to count visits with Google Analytics, so I know which pages are read. Nothing is loaded or sent until you agree, and you can change your mind at any time.', 'ar': 'أريد أن أحسب الزيارات بجوجل أناليتكس لأعرف أي الصفحات تُقرأ. لا شيء يُحمَّل ولا يُرسل قبل موافقتك، ويمكنك تغيير رأيك في أي وقت.'}[lang])}</p>
    <div class="consent-actions">
      <button type="button" class="btn btn-sm" id="consent-accept">{esc({'en': 'Allow analytics', 'ar': 'اسمح بالتحليل'}[lang])}</button>
      <button type="button" class="btn btn-sm btn-ghost" id="consent-reject">{esc({'en': 'No thanks', 'ar': 'لا شكرًا'}[lang])}</button>
    </div>
  </div>
</div>'''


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


def head_block(eyebrow, title, note=''):
    return f'<div class="head"><p class="eyebrow">{esc(eyebrow)}</p><h2 class="h2">{esc(title)}</h2>' + (f'<div class="head-row"><p class="lede">{esc(note)}</p></div>' if note else '') + '</div>'


def article_head(lang, depth, trail, h1, standfirst, meta, specimen_html=''):
    return (f'<div class="article-head">{crumb(lang, depth, trail)}'
            f'<h1 class="h1">{esc(h1)}</h1><p class="standfirst">{esc(standfirst)}</p>'
            f'<div class="meta-row">{meta}</div>{specimen_html}</div>')


def meta_item(value, label, last=False):
    body = f'<b>{esc(value)}</b> {esc(label)}' if label else esc(value)
    return f'<span>{body}</span>' + ('' if last else '<span class="dot">|</span>')


def specimen(cells):
    return '<dl class="specimen">' + ''.join(
        f'<div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>' for k, v in cells) + '</dl>'


def steps_list(items):
    out = []
    for i, it in enumerate(items):
        out.append('<li class="step"><div class="step-no">%02d</div><div><h3 class="step-h">%s</h3><p>%s</p></div></li>'
                   % (i + 1, esc(it[0]), esc(it[1])))
    return '<ol class="steps">' + ''.join(out) + '</ol>'


def spec_table(caption, head, rows):
    th = ''.join('<th>%s</th>' % esc(h) for h in head)
    tr = ''.join('<tr>' + ''.join('<td class="%s">%s</td>' % (c, esc(v)) for c, v in r) + '</tr>' for r in rows)
    return ('<div class="table-wrap"><table class="spec"><caption>%s</caption>'
            '<thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (esc(caption), th, tr))


def cta_block(kicker, title, body, button_label, url, note, external=False):
    icon = 'i-arrow-up-right' if external else 'i-arrow-right'
    rel_attr = ' rel="noopener" target="_blank"' if external else ''
    return (f'<div class="cta"><p class="cta-kicker">{esc(kicker)}</p><h2>{esc(title)}</h2><p>{esc(body)}</p>'
            f'<a class="btn" href="{esc(url)}"{rel_attr}>{esc(button_label)} '
            f'<span class="ar" aria-hidden="true"><svg width="16" height="16"><use href="#{icon}"/></svg></span></a>'
            f'<p class="btn-note">{esc(note)}</p></div>')


def next_nav(items):
    left = items[0]
    right = ''
    if len(items) > 1:
        r = items[1]
        right = '<div class="to"><p class="lbl">%s</p><a href="%s">%s →</a></div>' % (esc(r[0]), r[1], esc(r[2]))
    return ('<nav class="next-nav"><div><p class="lbl">%s</p><a href="%s">%s →</a></div>%s</nav>'
            % (esc(left[0]), left[1], esc(left[2]), right))
