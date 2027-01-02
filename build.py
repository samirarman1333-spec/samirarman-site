#!/usr/bin/env python3
"""Build the site into dist/.

Everything on every page comes from data/:
  data/site.json          the words, in English and Arabic
  data/eas.json           the 35 expert advisors
  data/strategies/*.json  one file per strategy; adding a strategy is adding a file

Adding a strategy = drop a JSON file in data/strategies/ and run this.
Adding an EA      = add one entry to data/eas.json.
No page is edited by hand, and every link is relative, so the whole dist/
can be copied to another address (or another repository) without a rewrite.

Run:  python3 build.py
"""
import collections
import datetime as dt
import html
import json
import re
import os
import shutil
import subprocess
import sys
import urllib.parse

ROOT = os.path.dirname(os.path.abspath(__file__))
# Where the pages are written, and the address every absolute URL points
# at. Both can be overridden for a deploy build, so the move to another
# address is one run and never an edit to this file.
DIST = os.environ.get('DIST_DIR') or os.path.join(ROOT, 'docs')
def _localize(obj, lang='en'):
    """Load a JSON tree as it stands. It used to fill the trial count the FAQ
    named; the trial offer was withdrawn on 28 December and the count went with
    it, so nothing is substituted any more."""
    return obj


SITE = _localize(json.load(open(os.path.join(ROOT, 'data/site.json'), encoding='utf-8')))
EAS = json.load(open(os.path.join(ROOT, 'data/eas.json'), encoding='utf-8'))
# The old site's own tags per product ("mt4 gold hedging trend"): the filter
# chips match any tag, so a product can sit in Gold and Hedging at once.
EA_TAGS = json.load(open(os.path.join(ROOT, 'data/ea-tags.json'), encoding='utf-8'))
# data/ea-prices.json is kept as a record of what the product pages said on one
# date. It is deliberately not loaded and never rendered: no price of any kind
# for an expert advisor appears on this site, and a number printed here would be
# a number someone has to remember to change. The price lives on the product's
# own MQL5 page, and the buy button goes there.

LANGS = ('en', 'ar')
DIR = {'en': 'ltr', 'ar': 'rtl'}
HTML_LANG = {'en': 'en', 'ar': 'ar'}
FAMILY_ORDER = ['hedging', 'gold', 'grid', 'breakout', 'trend', 'protect']

SPRITE = '<svg xmlns="http://www.w3.org/2000/svg" style="display:none">\n  <symbol id="i-play" viewBox="0 0 24 24"><path d="M8 5.5l10 6.5-10 6.5z" fill="currentColor"/></symbol>\n  <symbol id="i-arrow-right" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M4 12h15M13.5 6.5L19.5 12l-6 5.5"/></symbol>\n  <symbol id="i-arrow-up-right" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M7 17L17 7M8.5 7H17v8.5"/></symbol>\n  <symbol id="i-chevron-down" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M6 9.5l6 6 6-6"/></symbol>\n  <symbol id="i-menu" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M4 8h16M4 16h16"/></symbol>\n  <symbol id="i-close" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M6 6l12 12M18 6L6 18"/></symbol>\n  <symbol id="i-check" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M4.5 12.5l5 5 10-11"/></symbol>\n  <symbol id="i-doc" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M6 3.5h7l5 5v12H6z"/><path d="M13 3.5v5h5"/></symbol>\n  <symbol id="i-code" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M9 7l-5 5 5 5M15 7l5 5-5 5"/></symbol>\n  <symbol id="i-clock" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/></symbol>\n</svg>\n'

TELEGRAM = SITE['links']['telegram_personal']
# One constant to change when the site moves to the old address.
SITE_URL = (os.environ.get('SITE_URL')
            or 'https://samirarman1333-spec.github.io/samirarman-site')
_PAGE = None
# No price of any kind for an expert advisor appears on this site, and nothing
# here points at a price, a rental or a trial. Each card links to the MQL5 product page.


# ---------------------------------------------------------------- helpers
def t(node, lang):
    """A bilingual node -> a string in that language."""
    if isinstance(node, dict) and 'en' in node and 'ar' in node:
        return node[lang]
    return node


def esc(s):
    return html.escape(str(s), quote=True)


def rel(depth):
    return '../' * depth


def prefix(lang):
    """Where this language's pages live, relative to the site root."""
    return '' if lang == 'en' else 'ar/'


def asset(path, depth):
    """A relative link to a file under assets/, which lives at the site root."""
    return rel(depth) + path


def href(lang, path, depth, target_lang=None):
    """A relative link from a page of `lang` at `depth` to `path` in target_lang."""
    tl = target_lang or lang
    return rel(depth) + prefix(tl) + path


MQL5_SELLER = 'https://www.mql5.com/en/users/arman1333/seller'

def tg_link(text):
    return TELEGRAM + '?text=' + urllib.parse.quote(text)


MARKET_LABEL = {
    'gold': {'en': 'Gold', 'ar': 'الذهب'},
    'forex': {'en': 'Forex', 'ar': 'الفوركس'},
    'btc': {'en': 'Bitcoin', 'ar': 'بيتكوين'},
}


def money(amount, lang):
    return ('US$%d' % amount) if lang == 'en' else ('%d دولارًا أمريكيًا' % amount)


# ---------------------------------------------------------------- shell
def sprite():
    """The designer's ten symbols, inlined once per page at the top of body.
    One source file, no request, and <use href="#i-..."> works from file://."""
    return SPRITE


def page_url(path):
    """The absolute URL of a page, from its path inside the site root."""
    if path.endswith('index.html'):
        path = path[:-len('index.html')]
    return SITE_URL + '/' + path


def ld_script(obj):
    s = json.dumps(obj, ensure_ascii=False, separators=(',', ':'))
    s = s.replace('</', '<\\/')
    return '<script type="application/ld+json">%s</script>' % s


def ld_home(lang):
    """Person, the four kinds of work with their service prices, and the six
    questions exactly as they are on the page. No EA price appears anywhere."""
    brand = SITE['brand']['name']
    person = collections.OrderedDict([
        ('@type', 'Person'),
        ('name', brand),
        ('jobTitle', 'MetaTrader developer'),
        ('url', SITE_URL + '/'),
        ('sameAs', [SITE['links']['mql5'], SITE['links']['youtube'], SITE['links']['telegram_personal']]),
    ])
    services = []
    for r in SITE['prices']['rows']:
        price = t(r['price'], lang)
        nums = [int(x) for x in re.findall(r'\d+', price)]
        if not nums:
            continue
        offer = collections.OrderedDict([('@type', 'AggregateOffer' if len(nums) > 1 else 'Offer'),
                                         ('priceCurrency', 'USD'), ('lowPrice' if len(nums) > 1 else 'price', min(nums))])
        if len(nums) > 1:
            offer['highPrice'] = max(nums)
            offer['offerCount'] = len(nums)
        services.append(collections.OrderedDict([
            ('@type', 'Service'),
            ('name', t(r['work'], lang)),
            ('description', t(r['covers'], lang)),
            ('provider', collections.OrderedDict([('@type', 'Person'), ('name', brand)])),
            ('areaServed', collections.OrderedDict([('@type', 'Place'), ('name', 'Worldwide')])),
            ('offers', offer),
        ]))
    faq = collections.OrderedDict([
        ('@type', 'FAQPage'),
        ('mainEntity', [collections.OrderedDict([
            ('@type', 'Question'), ('name', t(q['q'], lang)),
            ('acceptedAnswer', collections.OrderedDict([('@type', 'Answer'), ('text', t(q['a'], lang))]))])
            for q in SITE['questions']['items']]),
    ])
    return ld_script(collections.OrderedDict([('@context', 'https://schema.org'), ('@graph', [person] + services + [faq])]))


def ld_crumb(items):
    """items: [(name, absolute url or None for the current page)]"""
    out = []
    for i, (name, url) in enumerate(items):
        e = collections.OrderedDict([('@type', 'ListItem'), ('position', i + 1), ('name', name)])
        if url:
            e['item'] = url
        out.append(e)
    return ld_script(collections.OrderedDict([('@context', 'https://schema.org'),
                                              ('@type', 'BreadcrumbList'), ('itemListElement', out)]))


def ld_crumb_with_faq(crumb_items, lang, pairs=None):
    """A breadcrumb, plus the page's own questions marked up as a FAQ.

    The questions are read from SITE['questions']['items'], the same list the
    page prints, so the markup cannot drift away from the visible text. No
    wording is added here: the names and answers are the ones already on the
    page."""
    out = []
    for i, (name, url) in enumerate(crumb_items):
        e = collections.OrderedDict([('@type', 'ListItem'), ('position', i + 1), ('name', name)])
        if url:
            e['item'] = url
        out.append(e)
    if pairs is None:
        pairs = [(t(q['q'], lang), t(q['a'], lang)) for q in SITE['questions']['items']]
    faq = collections.OrderedDict([
        ('@type', 'FAQPage'),
        ('mainEntity', [collections.OrderedDict([
            ('@type', 'Question'), ('name', name),
            ('acceptedAnswer', collections.OrderedDict([('@type', 'Answer'), ('text', text)]))])
            for name, text in pairs]),
    ])
    return ld_script(collections.OrderedDict([
        ('@context', 'https://schema.org'),
        ('@graph', [
            collections.OrderedDict([('@type', 'BreadcrumbList'), ('itemListElement', out)]),
            faq,
        ])]))


def fit_title(title, limit=60):
    """A title that fits the line a search result shows. The brand sits on one
    side of an em dash and the page's own words on the other; when the whole
    string is too long the descriptive half is kept and the brand is dropped,
    because the address already carries the name."""
    t = ' '.join(str(title).split())
    if len(t) <= limit:
        return t
    left, sep, right = t.rpartition(' — ')
    if sep and 25 <= len(left) <= limit:
        return left
    if sep and 25 <= len(right) <= limit:
        return right
    return t


def fit_desc(text, limit=160):
    """A description that fits, cut on a sentence and never mid-word. Whole
    sentences are kept while they fit; when the first sentence alone is too
    long the cut falls on a clause, and only then on a space."""
    t = ' '.join(str(text).split())
    if len(t) <= limit:
        return t
    out = ''
    for part in re.split(r'(?<=[.!?؟])\s+', t):
        cand = (out + ' ' + part).strip()
        if len(cand) > limit:
            break
        out = cand
    if len(out) >= 60:
        return out
    # one long sentence: fall back to the last clause that ends before the limit
    cut = t[:limit - 1]
    for sep in ('، ', ', ', '؛ ', '; ', ' — '):
        i = cut.rfind(sep)
        if i >= 60:
            return cut[:i].rstrip(' ،,؛;—') + '…'
    # nothing but spaces: never leave a half phrase hanging on a function word
    stop = {'a', 'an', 'the', 'of', 'to', 'and', 'or', 'with', 'that', 'is', 'are',
            'in', 'on', 'for', 'its', 'their', 'as', 'by', 'at', 'from', 'it'}
    words = cut.split()
    while words and words[-1].lower().strip('.,;:') in stop:
        words.pop()
    return ' '.join(words).rstrip(' ،,؛;:') + '…'


# Search-result wording for the pages rewritten as one set. It lives here, in
# one table keyed by output path, so the same words are not rebuilt by hand in
# a dozen templates and cannot drift apart between languages.
META_OVERRIDES = {}
try:
    with open(os.path.join(ROOT, 'data', 'meta_overrides.json'), encoding='utf-8') as _f:
        META_OVERRIDES = json.load(_f)
except Exception:
    META_OVERRIDES = {}


def preload_hero(depth):
    """The mask is a background image, so the browser does not ask for it until
    it has the stylesheet, and the hero sits black until it arrives. Preloaded
    per size: a phone fetches the 800 file and never the 2000 one."""
    return ('<link rel="preload" as="image" href="%s" type="image/webp" media="(min-width: 761px)" fetchpriority="high">'
            '<link rel="preload" as="image" href="%s" type="image/webp" media="(max-width: 760px)" fetchpriority="high">'
            % (asset('assets/img/brand/mask-hero-2000.webp', depth),
               asset('assets/img/brand/mask-hero-800.webp', depth)))


# Search Console holds the property at the registered prefix
# https://samirarman1333-spec.github.io/samirarman-site/ by HTML tag. Until this
# went in, the only copy of the token was on the old build, outside that prefix,
# where Google cannot re-check it. It belongs on the home page of the property
# itself, in both languages.
GOOGLE_VERIFY = '<meta name="google-site-verification" content="D3jgV7nRM-tUC-nUllYDeuW8qCGRdo4D3bODeNNdElc">'


def meta_description(lang, path, description):
    """The description this page actually prints: the override when the page has
    one, otherwise the words the template passed, fitted to the search-result
    length either way. Structured data reads the same string, so the markup and
    the meta tag cannot disagree."""
    ov = META_OVERRIDES.get(path) or {}
    return fit_desc(ov.get(lang + '_desc', description))


def head(lang, depth, title, description, page_class='', sheet='design', path='index.html', ld='', base='', verify=''):
    _ov = META_OVERRIDES.get(path)
    if _ov:
        title = _ov.get(lang + '_title', title)
        description = _ov.get(lang + '_desc', description)
    title = fit_title(title)
    description = meta_description(lang, path, description)
    base_tag = ('<base href="%s">' % base) if base else ''
    sheet_file = {'design': 'assets/design/pages/page.css',
                  'index': 'assets/design/pages/index.css',
                  'catalogue': 'assets/css/site.css'}[sheet]
    css = asset(sheet_file, depth)
    fav = asset('assets/img/favicon.svg', depth)
    apple = asset('assets/img/apple-touch-icon.png', depth)
    canon = page_url(path)
    base_path = path[len('ar/'):] if path.startswith('ar/') else path
    en_url = page_url(base_path)
    ar_url = page_url('ar/' + base_path)
    if path == '404.html':
        # One 404 serves the whole site, so its Arabic alternate is the Arabic
        # home page rather than an /ar/404.html that does not exist.
        en_url, ar_url = page_url('404.html'), page_url('ar/')
    og_img = SITE_URL + '/assets/img/og.jpg'
    return f'''<!doctype html>
<html lang="{HTML_LANG[lang]}" dir="{DIR[lang]}">
<head>
<meta charset="utf-8">
{base_tag}
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="theme-color" content="#14161a">
{verify}<link rel="canonical" href="{canon}">
<link rel="alternate" hreflang="en" href="{en_url}">
<link rel="alternate" hreflang="ar" href="{ar_url}">
<link rel="alternate" hreflang="x-default" href="{en_url}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:image" content="{og_img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:url" content="{canon}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{esc(SITE['brand']['name'])}">
<meta property="og:locale" content="{'en_GB' if lang == 'en' else 'ar_AR'}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(description)}">
<meta name="twitter:image" content="{og_img}">
<link rel="icon" href="{fav}" type="image/svg+xml">
<link rel="icon" href="{asset('assets/img/favicon-32.png', depth)}" sizes="32x32">
<link rel="apple-touch-icon" href="{apple}">
<link rel="stylesheet" href="{css}">
<link rel="stylesheet" href="{asset('assets/css/chrome.css', depth)}">
<script src="{asset('assets/js/consent.js', depth)}" defer></script>
<script src="{asset('assets/js/anchor.js', depth)}" defer></script>
{ld}
</head>
<body class="{page_class}">
'''


def header(lang, depth, current='', page=None):
    """The site head, from one place only: tpl.header. Every section item is a
    page of its own, so the calendar and week pages get the same six items as
    every other page instead of their own copy of the navigation."""
    _wire_tpl()
    # The language switch on the 404 page has no counterpart to point at: GitHub
    # Pages serves one 404 for the whole site, so /ar/404.html does not exist and
    # a switch to it lands the reader back on this same English page. It goes to
    # the Arabic home page instead, which is what someone at a dead end wants.
    switch_page = '' if page == '404.html' else (page or 'index.html')
    return (f'<a class="skip" href="#main">{"Skip to content" if lang == "en" else "تخطَّ إلى المحتوى"}</a>\n'
            + tpl.header(lang, depth, current, switch_page, {})
            + '<main id="main">\n')


def footer(lang, depth):
    """The site foot, from one place only: tpl.footer."""
    _wire_tpl()
    return tpl.footer(lang, depth)

def script(lang, depth, name):
    return f'<script src="{asset("assets/js/" + name, depth)}" defer></script>\n</body>\n</html>\n'


# ---------------------------------------------------------------- catalogue
def card(lang, depth, ea, pick=False, grid_pick=False):
    name = ea['name']
    blurb = t({'en': ea['blurb_en'], 'ar': ea['blurb_ar']}, lang)
    cover = ea_cover(ea)
    art = asset('assets/img/plate/%s.webp' % ea['slug'], depth)
    url = (rel(depth) + prefix(lang) + 'ea/%s/' % ea['slug']) if ea_available(lang, ea) else ea['url']
    ext = '' if ea_available(lang, ea) else ' rel="noopener" target="_blank"'
    plat = ea['platform']
    tag_cls = 'tag' + (' tag-mt5' if plat == 'MT5' else '')
    go = ('<span class="card-go" aria-hidden="true"><svg viewBox="0 0 16 16" width="13" height="13" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M3 8h9M8.5 4l4 4-4 4"/></svg></span>')
    cls = 'card pick' if pick else ('card grid-pick' if grid_pick else 'card')
    # A featured product also sits in its family grid. The script hides it there
    # while the strip is showing, but between first paint and the script running
    # it was on screen twice, which a slow connection turns into a second or two
    # of a heading claiming six above twelve cards. Hidden in the markup instead,
    # and the script still owns it from there.
    hide = ' style="display:none"' if grid_pick else ''
    flag = f'<span class="pick-flag">{"Pick" if lang == "en" else "اختيار"}</span>' if pick else ''
    if cover:
        art_html = ('<div class="plate plate-cover%s">%s<img src="%s" alt="" width="800" height="800" '
                    'loading="lazy" decoding="async"></div>'
                    % (' blend' if ea['slug'] in WHITE_GROUND else '', flag, asset(cover, depth)))
    else:
        art_html = ('<div class="plate">%s<img src="%s" alt="" width="640" height="480" '
                    'loading="lazy" decoding="async"></div>' % (flag, art))
    tag_html = ('<span class="%s">%s</span>' % (tag_cls, plat)
                if (not cover or ea['slug'] not in TAGLESS) else '')
    # No price on a card, ever: the price lives on the MQL5 product page and
    # changes there. A number here would be a number someone has to remember.
    return f'''<a class="{cls}" href="{esc(url)}"{ext}{hide}
   data-platform="{plat}" data-family="{ea['family']}" data-markets="{' '.join(ea['markets'])}"
   data-tags="{' '.join(EA_TAGS.get(ea['slug'], [plat.lower()]))}"
   data-name="{esc(name.lower())}">
  {art_html}
  <div class="card-body">
    <h3 class="card-name">{esc(name)}</h3>
    <p class="card-line">{esc(blurb)}</p>
  </div>
  <div class="card-foot">
    {tag_html}
    <span class="card-market">{esc(MARKET_LABEL[ea['markets'][0]][lang])}</span>
    {go}
  </div>
</a>'''


# ---------------------------------------------------------------- catalogue
def build_catalogue(lang, depth):
    c = SITE['catalogue']
    title = t(c['title'], lang)
    lede = t(c['lede'], lang)
    _by = {e['slug']: e for e in EAS}
    picks = [_by[x] for x in FEATURED_ORDER if x in _by]
    by_family = {f: [e for e in EAS if e['family'] == f] for f in FAMILY_ORDER}

    # The five filters the old site has, matched against the tags each product
    # already carries there. Nothing is dropped: every product keeps its
    # platform tag, so every product stays reachable.
    TAG_CHIPS = [('mt4', 'MT4'), ('mt5', 'MT5'), ('gold', t({'en': 'Gold', 'ar': 'الذهب'}, lang)),
                 ('hedging', t({'en': 'Hedging & Grid', 'ar': 'الهيدج والشبكة'}, lang)),
                 ('trend', t({'en': 'Trend & Breakout', 'ar': 'الترند والاختراق'}, lang))]
    chips = [f'<button type="button" class="chip" data-kind="all" data-value="all" aria-pressed="true">'
             f'{esc(t(c["all"], lang))}<span class="n">{len(EAS)}</span></button>']
    for tag, label in TAG_CHIPS:
        # The number on a chip must equal what appears when it is pressed.
        # A filter shows every product that matches, the ten featured ones
        # included, so the label counts the whole catalogue.
        n = sum(1 for e in EAS if tag in EA_TAGS.get(e['slug'], []))
        chips.append(f'<button type="button" class="chip" data-kind="tag" data-value="{tag}" aria-pressed="false">'
                     f'{esc(label)}<span class="n">{n}</span></button>')

    pick_cards = ''.join(card(lang, depth, e, pick=True) for e in picks)
    # The ten featured cards sit in their own row above, and they are also in
    # the family sections, marked grid-pick and hidden while the strip is
    # showing. A filter hides the strip and lets every match through, so a
    # featured product is reachable through its own platform chip too.
    fam_blocks = []
    for f in FAMILY_ORDER:
        items = by_family[f]
        if not items:
            continue
        fam = SITE['families'][f]
        fam_blocks.append(f'''<section class="family" data-family="{f}">
  <div class="family-head">
    <h3>{esc(t(fam['name'], lang))}</h3>
    <span class="fam-count">{sum(1 for e in items if e['slug'] not in FEATURED_ORDER)}</span>
    <p class="fam-note">{esc(t(fam['note'], lang))}</p>
  </div>
  <div class="grid">{''.join(card(lang, depth, e, grid_pick=e['slug'] in FEATURED_ORDER) for e in items)}</div>
</section>''')

    n_mt4 = sum(1 for e in EAS if e['platform'] == 'MT4')
    n_mt5 = sum(1 for e in EAS if e['platform'] == 'MT5')
    stats = [t(x, lang) for x in c['stats']]
    stats_html = ''.join(f'<li>{esc(s)}</li>' for s in stats)

    return (head(lang, depth, title + ' — ' + SITE['brand']['name'], t(c['lede'], lang), 'page-catalogue', 'catalogue',
                 path=prefix(lang) + 'ea/index.html',
                 ld=ld_crumb([(SITE['brand']['name'], page_url(prefix(lang))),
                              (nav_labels(lang)['eas'], None)]))
            + header(lang, depth, 'eas', 'ea/index.html')
            + f'''<section class="page-head">
  <div class="wrap">
    <p class="crumbs"><a href="{href(lang, '', depth)}">{'Home' if lang == 'en' else 'الرئيسية'}</a><span aria-hidden="true">/</span><span>{esc(t(c['eyebrow'], lang))}</span></p>
    <p class="eyebrow">{esc(t(c['eyebrow'], lang))}</p>
    <h1>{esc(title)}</h1>
    <p class="lede">{esc(lede)}</p>
    <ul class="stats">{stats_html}</ul>
  </div>
</section>
<div class="filters">
  <div class="wrap filter-in">
    <div class="chips" role="group" aria-label="{esc(t(c['filters_label'], lang))}">{''.join(chips)}</div>
    <label class="search">
      <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="7" cy="7" r="4.6"/><path d="M10.5 10.5 14 14"/></svg>
      <input type="search" id="ea-search" placeholder="{esc(t(c['search_placeholder'], lang))}" aria-label="{esc(t(c['search_placeholder'], lang))}">
    </label>
  </div>
  <div class="wrap"><p class="price-note">{esc(t({'en': 'No price is printed here on purpose: the price is on each product page on the MQL5 Market, and that page is the one that counts.', 'ar': 'لا سعر مطبوع هنا عن قصد: السعر على صفحة كل منتج في سوق MQL5، وتلك الصفحة هي المرجع.'}, lang))}</p></div>
</div>
<div class="wrap">
  <section class="section" id="picks" data-group="picks">
    <div class="section-head">
      <h2>{esc(t(c['picks_title'], lang))}</h2>
    </div>
    <p class="section-note">{esc(t(c['picks_note'], lang))}</p>
    <div class="picks">{pick_cards}</div>
  </section>

  <section class="section" id="all-eas">
    {''.join(fam_blocks)}
  </section>

  <div class="empty" id="ea-empty" role="status">
    <h3>{esc(t(c['empty_title'], lang))}</h3>
    <p>{esc(t(c['empty_body'], lang))}</p>
  </div>
</div>
'''
            + '</main>'
            + footer(lang, depth)
            + script(lang, depth, 'catalogue.js'))


# ---------------------------------------------------------------- legal pages
# Four documents, each one markdown file per language, written by the author and
# filled here. A new document is a new file plus one entry in LEGAL_DOCS.
LEGAL_DOCS = ['privacy', 'terms', 'refund', 'risk']


def load_legal(lang, slug):
    """Read one legal document: its front-matter facts and its markdown body."""
    path = os.path.join(ROOT, 'data/legal/%s/%s.md' % (lang, slug))
    text = open(path, encoding='utf-8').read()
    meta = {}
    m = re.match(r'<!--(.*?)-->\s*', text, re.S)
    if m:
        for line in m.group(1).strip().split('\n'):
            if ':' in line:
                k, v = line.split(':', 1)
                meta[k.strip()] = v.strip()
        text = text[m.end():]
    return meta, text


def _inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)

    def link(m):
        url = m.group(2)
        ext = ' rel="noopener" target="_blank"' if url.startswith('http') else ''
        return '<a href="%s"%s>%s</a>' % (url, ext, m.group(1))

    return re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', link, text)


def md_to_html(md):
    """The small subset these documents use: h2, h3, paragraphs, bullet and numbered lists."""
    out, para, lst = [], [], None

    def flush_para():
        if para:
            out.append('<p>%s</p>' % _inline(' '.join(para)))
            del para[:]

    def flush_list():
        nonlocal lst
        if lst:
            tag, items = lst
            out.append('<%s>%s</%s>' % (tag, ''.join('<li>%s</li>' % _inline(i) for i in items), tag))
            lst = None

    for raw in md.split('\n'):
        line = raw.rstrip()
        if not line.strip():
            flush_para()
            flush_list()
            continue
        m = re.match(r'^(#{2,3})\s+(.*)$', line)
        if m:
            flush_para()
            flush_list()
            tag = 'h2' if len(m.group(1)) == 2 else 'h3'
            out.append('<%s>%s</%s>' % (tag, _inline(m.group(2)), tag))
            continue
        m = re.match(r'^[-*]\s+(.*)$', line)
        if m:
            flush_para()
            if not lst or lst[0] != 'ul':
                flush_list()
                lst = ('ul', [])
            lst[1].append(m.group(1))
            continue
        m = re.match(r'^\d+\.\s+(.*)$', line)
        if m:
            flush_para()
            if not lst or lst[0] != 'ol':
                flush_list()
                lst = ('ol', [])
            lst[1].append(m.group(1))
            continue
        flush_list()
        para.append(line.strip())
    flush_para()
    flush_list()
    return '\n'.join(out)


def legal_parts(lang, slug):
    """The h1, the lede paragraph, the 'last updated' line, and the rest as html."""
    meta, md = load_legal(lang, slug)
    lines = [l.strip() for l in md.strip().split('\n')]
    h1 = ''
    if lines and lines[0].startswith('# '):
        h1 = lines[0][2:].strip()
        lines = lines[1:]
    while lines and not lines[0]:
        lines.pop(0)
    updated = ''
    if lines and (lines[0].lower().startswith('last updated') or lines[0].startswith('آخر تحديث')):
        updated = lines[0]
        lines = lines[1:]
    while lines and not lines[0]:
        lines.pop(0)
    stand, i = [], 0
    while i < len(lines) and lines[i] and not lines[i].startswith('#'):
        stand.append(lines[i])
        i += 1
    body = '\n'.join(lines[i:])
    return meta, h1, ' '.join(stand), updated, md_to_html(body)


def build_legal(lang, depth, slug):
    _wire_tpl()
    lab = nav_labels(lang)
    meta, h1, stand, updated, body = legal_parts(lang, slug)
    title = meta.get('title') or h1
    desc = meta.get('description', '')
    path = prefix(lang) + slug + '/index.html'
    return (head(lang, depth, title + ' — ' + SITE['brand']['name'], desc, 'page-legal', 'design',
                 path=path,
                 ld=ld_crumb([(SITE['brand']['name'], page_url(prefix(lang))), (title, None)]))
            + tpl.header(lang, depth, '', slug + '/index.html', lab)
            + '<main>' + SPRITE + '<div class="wrap">'
            + tpl.article_head(lang, depth, [(title, None)], h1, stand,
                               tpl.meta_item(updated, '', last=True))
            + '<section class="section"><div class="legal">' + body + '</div></section>'
            + '</div></main>' + tpl.footer(lang, depth, lab))


# ---------------------------------------------------------------- bidi
# A Latin run inside Arabic prose drags neighbouring punctuation with it: "(...mq4 ...)"
# loses its bracket to the left-hand side of the run. Each Latin run is wrapped in
# <bdi> so it is isolated and the sentence keeps its own brackets and commas.
_BDI_ENT = r'&[#A-Za-z0-9]+;'
_BDI_WORD = (r'\.?[A-Za-z0-9]+(?:[.:/+%$#_@\-\u2013][A-Za-z0-9]+'
             r'|' + _BDI_ENT + r'[A-Za-z0-9]+)*')
# a whole Latin phrase stays one run, so "Samir Arman" and "Strategy Tester" are not
# re-ordered word by word inside an Arabic sentence
BDI_RUN = re.compile(_BDI_WORD + r'(?:[ \u00a0]+' + _BDI_WORD + r')*')


def _bdi_segment(text):
    """Latin runs get <bdi>, HTML entities are left whole: wrapping one splits
    "&quot;" into "&<bdi>quot</bdi>;" and the page then prints the entity."""
    out = []
    for k, part in enumerate(re.split(r'(&[#A-Za-z0-9]+;)', text)):
        out.append(part if k % 2 else BDI_RUN.sub(lambda m: '<bdi>%s</bdi>' % m.group(0), part))
    return ''.join(out)


def bdi_isolate(page):
    """Wrap every Latin run in <bdi>, in body text only (never in tags, scripts or styles)."""
    i = page.find('<body')
    if i < 0:
        return page
    head, body = page[:i], page[i:]
    blocks = re.split(r'(<script\b.*?</script>|<style\b.*?</style>|<bdi\b[^>]*>.*?</bdi>)',
                      body, flags=re.S)
    out = []
    for k, block in enumerate(blocks):
        if k % 2:                      # script, style or an existing <bdi>: untouched
            out.append(block)
            continue
        chunks = re.split(r'(<[^>]*>)', block)
        for j, chunk in enumerate(chunks):
            out.append(chunk if j % 2 else _bdi_segment(chunk))
    return head + ''.join(out)


# ---------------------------------------------------------------- write
def write(path, content):
    if path.endswith('.html') and path.startswith('ar/'):
        content = bdi_isolate(content)
    if path.endswith('.html'):
        # Every document closes its body and its html. Pages that end at the
        # footer tag are invalid, and a parser that is strict drops the footer.
        if '</body>' not in content:
            content = content.rstrip('\n') + '\n</body>\n'
        if '</html>' not in content:
            content = content.rstrip('\n') + '\n</html>\n'
    full = os.path.join(DIST, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'w', encoding='utf-8') as fh:
        fh.write(content)
    return full


def copy_assets():
    src = os.path.join(ROOT, 'assets')
    dst = os.path.join(DIST, 'assets')
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    shutil.copytree(src, dst)


# ---------------------------------------------------------------- strategies
def load_strategies():
    d = os.path.join(ROOT, 'data/strategies')
    out = []
    for fn in sorted(os.listdir(d)):
        if fn.endswith('.json'):
            out.append(json.load(open(os.path.join(d, fn), encoding='utf-8')))
    return sorted(out, key=lambda s: s.get('order', 99))


STRATS = load_strategies()


def video_block(lang, depth, st):
    v = st['video']
    poster = asset(v['poster'], depth)
    label = t({'en': 'Play the video', 'ar': 'شغّل الفيديو'}, lang)
    return f'''<figure class="video-block">
  <button class="video-facade" type="button" data-video="{v['id']}" aria-label="{esc(label)}: {esc(t(v['title'], lang))}">
    <img src="{poster}" alt="" width="1280" height="720" loading="lazy" decoding="async">
    <span class="video-play" aria-hidden="true"></span>
    <span class="video-label">{esc(label)}</span>
  </button>
  <figcaption>{esc(t(v['caption'], lang))}</figcaption>
</figure>'''


def block_html(lang, b):
    kind = b['type']
    if kind == 'p':
        return f'<p>{esc(t(b["text"], lang))}</p>'
    if kind == 'h3':
        return f'<h3>{esc(t(b["text"], lang))}</h3>'
    if kind in ('ol', 'ul'):
        items = ''.join(f'<li>{esc(t(i, lang))}</li>' for i in b['items'])
        return f'<{kind}>{items}</{kind}>'
    return ''


def build_strategy(lang, depth, st):
    title = t(st['title'], lang)
    summary = t(st['summary'], lang)
    sections = []
    for i, sec in enumerate(st['sections']):
        body = ''.join(block_html(lang, b) for b in sec['blocks'])
        sections.append(f'<h2>{esc(t(sec["heading"], lang))}</h2>{body}')
        if i == 1 and st.get('figures'):
            fig = st['figures'][0]
            sections.append(f'''<figure class="figure">
  <img src="{asset(fig['src'], depth)}" alt="{esc(t(fig['alt'], lang))}" loading="lazy" decoding="async">
  <figcaption>{esc(t(fig['caption'], lang))}</figcaption>
</figure>''')
    if len(st.get('figures', [])) > 1:
        fig = st['figures'][1]
        sections.append(f'''<figure class="figure">
  <img src="{asset(fig['src'], depth)}" alt="{esc(t(fig['alt'], lang))}" loading="lazy" decoding="async">
  <figcaption>{esc(t(fig['caption'], lang))}</figcaption>
</figure>''')

    by_slug = {e['slug']: e for e in EAS}
    cards = ''.join(card(lang, depth, by_slug[s]) for s in st['eas'] if s in by_slug)
    all_link = st.get('eas_all')
    more = ''
    if all_link:
        more = f'<a class="more-link" href="{href(lang, all_link["href"], depth)}">{esc(t(all_link["label"], lang))} →</a>'

    cta = st['cta']
    msg = t(cta['message'], lang)
    cta_html = f'''<aside class="cta-band">
  <h2>{esc(t(cta['title'], lang))}</h2>
  <p>{esc(t(cta['body'], lang))}</p>
  <a class="btn" href="{esc(tg_link(msg))}" rel="noopener" target="_blank">{esc(t(cta['button'], lang))}</a>
  <a class="secondary" href="{href(lang, 'request/', depth)}">{esc({'en':'Other ways to send it','ar':'طرق أخرى للإرسال'}[lang])}</a>
</aside>'''

    kicker = t(st['kicker'], lang)
    meta = ' · '.join([
        f'{st["read_minutes"]} ' + ('min read' if lang == 'en' else 'دقائق قراءة'),
        ('video' if lang == 'en' else 'فيديو'),
        ('updated ' if lang == 'en' else 'حُدّثت ') + st['updated'],
    ])
    body = (head(lang, depth, title + ' — ' + SITE['brand']['name'], summary, 'page-strategy')
            + header(lang, depth, 'strategies', _PAGE or 'strategies/index.html')
            + f'''<article>
  <div class="wrap">
    <div class="article-head">
      <p class="crumbs"><a href="{href(lang, '', depth)}">{'Home' if lang == 'en' else 'الرئيسية'}</a><span aria-hidden="true">/</span><a href="{href(lang, 'strategies/', depth)}">{esc(t(SITE['nav'][0]['label'], lang))}</a><span aria-hidden="true">/</span><span>{esc(kicker)}</span></p>
      <p class="eyebrow">{esc(kicker)}</p>
      <h1>{esc(title)}</h1>
      <p class="summary">{esc(summary)}</p>
      <div class="article-meta"><span>{esc(meta)}</span></div>
    </div>
  </div>
  <div class="wrap">
    {video_block(lang, depth, st)}
    <div class="prose">
      {''.join(sections)}
      <h2>{esc({'en':'In my expert advisors','ar':'في مستشاراتي'}[lang])}</h2>
      <p>{esc({'en':'The same idea, with the settings already built and the protections on. Each one is sold on the MQL5 Market.','ar':'الفكرة نفسها، بالإعدادات جاهزة والحمايات مفعّلة. وكل واحد منها يُباع على سوق MQL5.'}[lang])}</p>
      <div class="eas-row">{cards}</div>
      {more}
    </div>
    {cta_html}
  </div>
</article>
'''
            + footer(lang, depth)
            + script(lang, depth, 'video.js'))
    return body


def build_strategies(lang, depth):
    cards = []
    for st in STRATS:
        poster = asset(st['video']['poster'].replace('hedging-video', 'hedging-video-ar') if lang == 'ar' else st['video']['poster'], depth)
        cards.append(f'''<a class="strategy-card" href="{href(lang, 'strategies/' + st['slug'] + '/', depth)}">
  <div class="sc-art"><img src="{poster}" alt="" loading="lazy" decoding="async"></div>
  <div class="sc-body">
    <span class="k">{esc(t(st['kicker'], lang))}</span>
    <h3>{esc(t(st['title'], lang))}</h3>
    <p>{esc(t(st['summary'], lang))}</p>
    <span class="sc-meta">{st['read_minutes']} {'min read' if lang == 'en' else 'دقائق قراءة'} · {'video' if lang == 'en' else 'فيديو'}</span>
  </div>
</a>''')
    title = {'en': 'Strategies, explained one by one.', 'ar': 'الاستراتيجيات، واحدة واحدة.'}[lang]
    lede = {'en': 'Each strategy is a page of its own: how it works, where it breaks, the charts, a video, and the expert advisors that trade it. If you want one built for your own account, every page ends with one tap to Telegram.',
            'ar': 'كل استراتيجية صفحة مستقلة: كيف تعمل، وأين تنكسر، والرسوم، والفيديو، والمستشارات التي تتداولها. وإن أردت واحدة مبنية لحسابك، فكل صفحة تنتهي بضغطة واحدة إلى تيليجرام.'}[lang]
    return (head(lang, depth, title + ' — ' + SITE['brand']['name'], lede, 'page-strategies', 'index')
            + header(lang, depth, 'strategies', _PAGE or 'strategies/index.html')
            + f'''<section class="page-head">
  <div class="wrap">
    <p class="crumbs"><a href="{href(lang, '', depth)}">{'Home' if lang == 'en' else 'الرئيسية'}</a><span aria-hidden="true">/</span><span>{esc(t(SITE['nav'][0]['label'], lang))}</span></p>
    <p class="eyebrow">{'The branch' if lang == 'en' else 'الفرع'}</p>
    <h1>{esc(title)}</h1>
    <p class="lede">{esc(lede)}</p>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <div class="strategy-list">{''.join(cards)}</div>
  </div>
</section>
'''
            + footer(lang, depth))


# ---------------------------------------------------------------- home
def load_strategies():
    d = os.path.join(ROOT, 'data/strategies')
    out = []
    for fn in sorted(os.listdir(d)):
        if fn.endswith('.json'):
            out.append(json.load(open(os.path.join(d, fn), encoding='utf-8')))
    return sorted(out, key=lambda s: s.get('order', 99))


STRATS = load_strategies()


def video_block(lang, depth, st):
    v = st['video']
    poster = asset(v['poster'], depth)
    label = t({'en': 'Play the video', 'ar': 'شغّل الفيديو'}, lang)
    return f'''<figure class="video-block">
  <button class="video-facade" type="button" data-video="{v['id']}" aria-label="{esc(label)}: {esc(t(v['title'], lang))}">
    <img src="{poster}" alt="" width="1280" height="720" loading="lazy" decoding="async">
    <span class="video-play" aria-hidden="true"></span>
    <span class="video-label">{esc(label)}</span>
  </button>
  <figcaption>{esc(t(v['caption'], lang))}</figcaption>
</figure>'''


def block_html(lang, b):
    kind = b['type']
    if kind == 'p':
        return f'<p>{esc(t(b["text"], lang))}</p>'
    if kind == 'h3':
        return f'<h3>{esc(t(b["text"], lang))}</h3>'
    if kind in ('ol', 'ul'):
        items = ''.join(f'<li>{esc(t(i, lang))}</li>' for i in b['items'])
        return f'<{kind}>{items}</{kind}>'
    return ''


def build_strategy(lang, depth, st):
    title = t(st['title'], lang)
    summary = t(st['summary'], lang)
    sections = []
    for i, sec in enumerate(st['sections']):
        body = ''.join(block_html(lang, b) for b in sec['blocks'])
        sections.append(f'<h2>{esc(t(sec["heading"], lang))}</h2>{body}')
        if i == 1 and st.get('figures'):
            fig = st['figures'][0]
            sections.append(f'''<figure class="figure">
  <img src="{asset(fig['src'], depth)}" alt="{esc(t(fig['alt'], lang))}" loading="lazy" decoding="async">
  <figcaption>{esc(t(fig['caption'], lang))}</figcaption>
</figure>''')
    if len(st.get('figures', [])) > 1:
        fig = st['figures'][1]
        sections.append(f'''<figure class="figure">
  <img src="{asset(fig['src'], depth)}" alt="{esc(t(fig['alt'], lang))}" loading="lazy" decoding="async">
  <figcaption>{esc(t(fig['caption'], lang))}</figcaption>
</figure>''')

    by_slug = {e['slug']: e for e in EAS}
    cards = ''.join(card(lang, depth, by_slug[s]) for s in st['eas'] if s in by_slug)
    all_link = st.get('eas_all')
    more = ''
    if all_link:
        more = f'<a class="more-link" href="{href(lang, all_link["href"], depth)}">{esc(t(all_link["label"], lang))} →</a>'

    cta = st['cta']
    msg = t(cta['message'], lang)
    cta_html = f'''<aside class="cta-band">
  <h2>{esc(t(cta['title'], lang))}</h2>
  <p>{esc(t(cta['body'], lang))}</p>
  <a class="btn" href="{esc(tg_link(msg))}" rel="noopener" target="_blank">{esc(t(cta['button'], lang))}</a>
  <a class="secondary" href="{href(lang, 'request/', depth)}">{esc({'en':'Other ways to send it','ar':'طرق أخرى للإرسال'}[lang])}</a>
</aside>'''

    kicker = t(st['kicker'], lang)
    meta = ' · '.join([
        f'{st["read_minutes"]} ' + ('min read' if lang == 'en' else 'دقائق قراءة'),
        ('video' if lang == 'en' else 'فيديو'),
        ('updated ' if lang == 'en' else 'حُدّثت ') + st['updated'],
    ])
    body = (head(lang, depth, title + ' — ' + SITE['brand']['name'], summary, 'page-strategy')
            + header(lang, depth, 'strategies', _PAGE or 'strategies/index.html')
            + f'''<article>
  <div class="wrap">
    <div class="article-head">
      <p class="crumbs"><a href="{href(lang, '', depth)}">{'Home' if lang == 'en' else 'الرئيسية'}</a><span aria-hidden="true">/</span><a href="{href(lang, 'strategies/', depth)}">{esc(t(SITE['nav'][0]['label'], lang))}</a><span aria-hidden="true">/</span><span>{esc(kicker)}</span></p>
      <p class="eyebrow">{esc(kicker)}</p>
      <h1>{esc(title)}</h1>
      <p class="summary">{esc(summary)}</p>
      <div class="article-meta"><span>{esc(meta)}</span></div>
    </div>
  </div>
  <div class="wrap">
    {video_block(lang, depth, st)}
    <div class="prose">
      {''.join(sections)}
      <h2>{esc({'en':'In my expert advisors','ar':'في مستشاراتي'}[lang])}</h2>
      <p>{esc({'en':'The same idea, with the settings already built and the protections on. Each one is sold on the MQL5 Market.','ar':'الفكرة نفسها، بالإعدادات جاهزة والحمايات مفعّلة. وكل واحد منها يُباع على سوق MQL5.'}[lang])}</p>
      <div class="eas-row">{cards}</div>
      {more}
    </div>
    {cta_html}
  </div>
</article>
'''
            + footer(lang, depth)
            + script(lang, depth, 'video.js'))
    return body


def build_strategies(lang, depth):
    cards = []
    for st in STRATS:
        poster = asset(st['video']['poster'].replace('hedging-video', 'hedging-video-ar') if lang == 'ar' else st['video']['poster'], depth)
        cards.append(f'''<a class="strategy-card" href="{href(lang, 'strategies/' + st['slug'] + '/', depth)}">
  <div class="sc-art"><img src="{poster}" alt="" loading="lazy" decoding="async"></div>
  <div class="sc-body">
    <span class="k">{esc(t(st['kicker'], lang))}</span>
    <h3>{esc(t(st['title'], lang))}</h3>
    <p>{esc(t(st['summary'], lang))}</p>
    <span class="sc-meta">{st['read_minutes']} {'min read' if lang == 'en' else 'دقائق قراءة'} · {'video' if lang == 'en' else 'فيديو'}</span>
  </div>
</a>''')
    title = {'en': 'Strategies, explained one by one.', 'ar': 'الاستراتيجيات، واحدة واحدة.'}[lang]
    lede = {'en': 'Each strategy is a page of its own: how it works, where it breaks, the charts, a video, and the expert advisors that trade it. If you want one built for your own account, every page ends with one tap to Telegram.',
            'ar': 'كل استراتيجية صفحة مستقلة: كيف تعمل، وأين تنكسر، والرسوم، والفيديو، والمستشارات التي تتداولها. وإن أردت واحدة مبنية لحسابك، فكل صفحة تنتهي بضغطة واحدة إلى تيليجرام.'}[lang]
    return (head(lang, depth, title + ' — ' + SITE['brand']['name'], lede, 'page-strategies', 'index')
            + header(lang, depth, 'strategies', _PAGE or 'strategies/index.html')
            + f'''<section class="page-head">
  <div class="wrap">
    <p class="crumbs"><a href="{href(lang, '', depth)}">{'Home' if lang == 'en' else 'الرئيسية'}</a><span aria-hidden="true">/</span><span>{esc(t(SITE['nav'][0]['label'], lang))}</span></p>
    <p class="eyebrow">{'The branch' if lang == 'en' else 'الفرع'}</p>
    <h1>{esc(title)}</h1>
    <p class="lede">{esc(lede)}</p>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <div class="strategy-list">{''.join(cards)}</div>
  </div>
</section>
'''
            + footer(lang, depth))


# ---------------------------------------------------------------- home
def build_home(lang, depth):
    h = SITE['hero']
    facts = ''.join(f'<li>{esc(t(f, lang))}</li>' for f in h['facts'])
    picks = [e for e in EAS if e['featured']][:4]
    pick_cards = ''.join(card(lang, depth, e) for e in picks)

    branch_strat = {'en': 'Strategies', 'ar': 'الاستراتيجيات'}[lang]
    branch_eas = {'en': 'Expert advisors', 'ar': 'المستشارات'}[lang]

    work_items = ''.join(
        f'''<div class="work-item"><span class="work-n">{w['n']}</span><div>
      <h3>{esc(t(w['title'], lang))}</h3><p>{esc(t(w['body'], lang))}</p></div></div>'''
        for w in SITE['work']['items'])

    rows = ''.join(
        f'''<tr><td class="work">{esc(t(r['work'], lang))}</td>
      <td class="covers">{esc(t(r['covers'], lang))}</td>
      <td class="price">{esc(t(r['price'], lang))}{f'<span class="note">{esc(t(r["note"], lang))}</span>' if r.get('note') else ''}</td></tr>'''
        for r in SITE['prices']['rows'])

    steps = ''.join(
        f'''<div class="step"><span class="n">{s['n']}</span><h3>{esc(t(s['title'], lang))}</h3><p>{esc(t(s['body'], lang))}</p></div>'''
        for s in SITE['how']['steps'])

    faq = ''.join(
        f'''<details><summary>{esc(t(q['q'], lang))}</summary><div class="a">{esc(t(q['a'], lang))}</div></details>'''
        for q in SITE['questions']['items'])

    c = SITE['contact']
    lede = t(c['lede'], lang)
    tg = ''.join(f'''<li><a href="{esc(item['url'])}" rel="noopener" target="_blank"><span class="l">{esc(t(item['label'], lang))}</span><span class="n">{esc(t(item['note'], lang))}</span></a></li>''' for item in c['tg'])
    pay = ''.join(f'<li>{esc(p)}</li>' for p in c['pay_methods'])
    br = SITE['broker']

    return (head(lang, depth, SITE['brand']['name'] + ' — ' + t(SITE['hero']['title'], lang), t(h['lede'], lang), 'page-home')
            + header(lang, depth, 'home', 'index.html')
            + f'''<section class="hero">
  <div class="wrap">
    <p class="eyebrow">{esc(t(h['eyebrow'], lang))}</p>
    <h1>{esc(t(h['title'], lang))}</h1>
    <p class="lede">{esc(t(h['lede'], lang))}</p>
    <div class="hero-actions">
      <a class="btn" href="{href(lang, 'request/', depth)}">{esc(t(SITE['cta'], lang))}</a>
      <a class="btn btn-ghost" href="{href(lang, 'strategies/', depth)}">{esc(t(SITE['nav'][0]['label'], lang))}</a>
    </div>
    <ul class="facts">{facts}</ul>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head"><h2>{'Two branches' if lang == 'en' else 'فرعان'}</h2></div>
    <div class="branches">
      <a class="branch" href="{href(lang, 'strategies/', depth)}">
        <span class="k">{'Branch one' if lang == 'en' else 'الفرع الأول'}</span>
        <h3>{esc(branch_strat)}</h3>
        <p>{'The ideas behind the EAs, each on its own page: how it works, where it breaks, the charts and the video.' if lang == 'en' else 'الأفكار التي تقف خلف المستشارات، كل واحدة في صفحتها: كيف تعمل، وأين تنكسر، والرسوم، والفيديو.'}</p>
        <span class="more">{'Read the strategies' if lang == 'en' else 'اقرأ الاستراتيجيات'} →</span>
      </a>
      <a class="branch" href="{href(lang, 'ea/', depth)}">
        <span class="k">{'Branch two' if lang == 'en' else 'الفرع الثاني'}</span>
        <h3>{esc(branch_eas)}</h3>
        <p>{'Thirty-five published on the MQL5 Market, grouped by what they do.' if lang == 'en' else 'خمسة وثلاثون منشورًا على سوق MQL5، مجموعة حسب ما تفعله.'}</p>
        <span class="more">{'Open the catalogue' if lang == 'en' else 'افتح الكتالوج'} →</span>
      </a>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head"><h2>{esc(t(SITE['catalogue']['picks_title'], lang))}</h2>
      <a class="count" href="{href(lang, 'ea/', depth)}">{'All thirty-five' if lang == 'en' else 'الخمسة والثلاثون'} →</a></div>
    <div class="picks">{pick_cards}</div>
  </div>
</section>

<section class="section band" id="work">
  <div class="wrap">
    <p class="eyebrow">{esc(t(SITE['work']['eyebrow'], lang))}</p>
    <h2>{esc(t(SITE['work']['title'], lang))}</h2>
    <p class="lede">{esc(t(SITE['work']['lede'], lang))}</p>
    <div class="work-grid" style="margin-top:34px">{work_items}</div>
  </div>
</section>

<section class="section" id="prices">
  <div class="wrap">
    <h2>{esc(t(SITE['prices']['title'], lang))}</h2>
    <p class="lede">{esc(t(SITE['prices']['lede'], lang))}</p>
    <table class="price-table">
      <thead><tr><th>{esc(t(SITE['prices']['head']['work'], lang))}</th><th>{esc(t(SITE['prices']['head']['covers'], lang))}</th><th>{esc(t(SITE['prices']['head']['price'], lang))}</th></tr></thead>
      <tbody>{rows}</tbody>
    </table>
    <p class="fineprint">{esc(t(SITE['prices']['tiers'], lang))}</p>
    <p class="fineprint">{esc(t(SITE['prices']['terms'], lang))}</p>
  </div>
</section>

<section class="section band" id="how">
  <div class="wrap">
    <h2>{esc(t(SITE['how']['title'], lang))}</h2>
    <p class="lede">{esc(t(SITE['how']['lede'], lang))}</p>
    <div class="steps" style="margin-top:30px">{steps}</div>
  </div>
</section>

<section class="section" id="questions">
  <div class="wrap-narrow">
    <h2>{esc(t(SITE['questions']['title'], lang))}</h2>
    <div class="faq" style="margin-top:20px">{faq}</div>
  </div>
</section>

<section class="section band" id="contact">
  <div class="wrap">
    <h2>{esc(t(c['title'], lang))}</h2>
    <p class="lede">{esc(lede)}</p>
    <div class="contact-grid" style="margin-top:28px">
      <div>
        <h3>{esc(t(c['tg_title'], lang))}</h3>
        <p class="muted" style="font-size:14px">{esc(t(c['tg_lede'], lang))}</p>
        <ul class="tg-list">{tg}</ul>
      </div>
      <div>
        <h3>{esc(t(c['pay_title'], lang))}</h3>
        <p class="muted" style="font-size:14px">{esc(t(c['pay_lede'], lang))}</p>
        <ul class="pay-list">{pay}</ul>
        <div style="margin-top:26px">
          <h3>{esc(t(br['title'], lang))}</h3>
          <p class="muted" style="font-size:14px">{esc(t(br['body'], lang))}</p>
          <p style="margin-top:12px"><a class="btn btn-ghost btn-sm" href="{esc(SITE['links']['broker_affiliate'])}" rel="noopener sponsored" target="_blank">{esc(t(br['cta'], lang))} · Exness</a></p>
          <p class="disclosure"><strong>{'Affiliate link.' if lang == 'en' else 'رابط بالعمولة.'}</strong> {esc(t(br['disclosure'], lang))}</p>
        </div>
      </div>
    </div>
  </div>
</section>

<section class="section" id="about">
  <div class="wrap-narrow">
    <h2>{esc(t(SITE['about']['title'], lang))}</h2>
    <p class="lede">{esc(t(SITE['about']['body'], lang))}</p>
  </div>
</section>
'''
            + footer(lang, depth))


# ---------------------------------------------------------------- request
REQUEST_OPTIONS = [
    {"key": "new",
     "anchor": "new",
     "title": {"en": "A new EA, indicator or script", "ar": "مستشار أو مؤشر أو سكربت جديد"},
     "body": {"en": "Written in MQL4 or MQL5 from your specification, delivered as full source that stays yours.",
              "ar": "مكتوب بـ MQL4 أو MQL5 من مواصفاتك، ويُسلَّم كودًا كاملًا يبقى لك."},
     "msg": {"en": "Hello Samir, I want a new EA built.\nPlatform: MT4 / MT5\nWhat it should do: ...\nSymbol and timeframe: ...\nWhen you would like it: ...",
             "ar": "مرحبًا سمير، أريد بناء مستشار جديد.\nالمنصة: MT4 / MT5\nما يجب أن يفعله: ...\nالرمز والإطار الزمني: ...\nالموعد الذي تريده: ..."}},
    {"key": "change",
     "anchor": "change",
     "title": {"en": "A change, a fix or an addition", "ar": "تعديل أو إصلاح أو إضافة"},
     "body": {"en": "On an existing source file of yours, with a price agreed before I start.",
              "ar": "على ملف مصدري تملكه، بسعر نتفق عليه قبل أن أبدأ."},
     "msg": {"en": "Hello Samir, I want a change on an EA I own.\nPlatform: MT4 / MT5\nWhat it does now: ...\nWhat it should do instead: ...",
             "ar": "مرحبًا سمير، أريد تعديلًا على مستشار أملكه.\nالمنصة: MT4 / MT5\nما يفعله الآن: ...\nوما يجب أن يفعله بدلًا من ذلك: ..."}},
    {"key": "convert",
     "anchor": "convert",
     "title": {"en": "A conversion between MQL4 and MQL5", "ar": "تحويل بين MQL4 و MQL5"},
     "body": {"en": "In either direction, full source in and full source out.",
              "ar": "في أي اتجاه، الكود كاملًا دخولًا وخروجًا."},
     "msg": {"en": "Hello Samir, I want an EA converted.\nFrom: MQL4 / MQL5\nTo: MQL5 / MQL4\nWhat it does: ...",
             "ar": "مرحبًا سمير، أريد تحويل مستشار.\nمن: MQL4 / MQL5\nإلى: MQL5 / MQL4\nما يفعله: ..."}},
    {"key": "listing",
     "anchor": "listing",
     "title": {"en": "The listing for your product", "ar": "إدراج منتجك"},
     "body": {"en": "A description in English and the five images the product page needs. No source file is needed for this one.",
              "ar": "وصف بالإنجليزية وخمس صور تحتاجها صفحة المنتج. هذه الخدمة لا تحتاج ملفًا مصدريًا."},
     "msg": {"en": "Hello Samir, I want the listing for a product.\nProduct: ...\nPlatform: MT4 / MT5\nDescription, images, or both: ...",
             "ar": "مرحبًا سمير، أريد إدراج منتج.\nالمنتج: ...\nالمنصة: MT4 / MT5\nالوصف أم الصور أم الاثنان: ..."}},
]


def build_request(lang, depth):
    c = SITE['contact']
    opts = []
    for o in REQUEST_OPTIONS:
        msg = t(o['msg'], lang)
        opts.append(f'''<div class="req-option">
  <div>
    <h3>{esc(t(o['title'], lang))}</h3>
    <p>{esc(t(o['body'], lang))}</p>
    <pre class="msg">{esc(msg)}</pre>
  </div>
  <div><a class="btn" href="{esc(tg_link(msg))}" rel="noopener" target="_blank">{esc({'en': 'Open Telegram', 'ar': 'افتح تيليجرام'}[lang])}</a></div>
</div>''')
    pay = ''.join(f'<li>{esc(p)}</li>' for p in c['pay_methods'])
    title = {'en': 'Send me the EA.', 'ar': 'أرسل لي المستشار.'}[lang]
    lede = {'en': 'Pick the kind of work. Telegram opens with the message already written, and you can edit it before you send. There is no form on this site and nothing is stored here: what you see in the box is exactly what arrives to me.',
            'ar': 'اختر نوع العمل. يفتح تيليجرام والرسالة مكتوبة، ويمكنك تعديلها قبل أن ترسل. لا يوجد نموذج على هذا الموقع ولا يُخزَّن فيه شيء: ما تراه في الصندوق هو بالضبط ما يصلني.'}[lang]
    note = {'en': 'Nothing is sent until you press send inside Telegram. If you would rather write it yourself, the personal account is below.',
            'ar': 'لا يُرسل شيء حتى تضغط إرسال داخل تيليجرام. وإن فضّلت أن تكتبها بنفسك، فالحساب الشخصي أدناه.'}[lang]
    return (head(lang, depth, title + ' — ' + SITE['brand']['name'], lede, 'page-request', 'index')
            + header(lang, depth, 'request', 'request/index.html')
            + f'''<section class="page-head">
  <div class="wrap">
    <p class="crumbs"><a href="{href(lang, '', depth)}">{'Home' if lang == 'en' else 'الرئيسية'}</a><span aria-hidden="true">/</span><span>{'Request' if lang == 'en' else 'الطلب'}</span></p>
    <p class="eyebrow">{'The request path' if lang == 'en' else 'مسار الطلب'}</p>
    <h1>{esc(title)}</h1>
    <p class="lede">{esc(t(c['lede'], lang))}</p>
    <div class="req-grid">{''.join(opts)}</div>
    <p class="req-note">{esc(note)}</p>
  </div>
</section>
<section class="section band">
  <div class="wrap">
    <h2>{esc(t(c['tg_title'], lang))}</h2>
    <div class="contact-grid" style="margin-top:20px">
      <div><ul class="tg-list">{''.join(f'<li><a href="{esc(i["url"])}" rel="noopener" target="_blank"><span class="l">{esc(t(i["label"], lang))}</span><span class="n">{esc(t(i["note"], lang))}</span></a></li>' for i in c['tg'])}</ul></div>
      <div><h3>{esc(t(c['pay_title'], lang))}</h3><p class="muted" style="font-size:14px">{esc(t(c['pay_lede'], lang))}</p><ul class="pay-list">{pay}</ul></div>
    </div>
  </div>
</section>
'''
            + footer(lang, depth))


# ---------------------------------------------------------------- sitemap
# ---------------------------------------------------------------- calendar
# The economic calendar. Data: data/calendar.json, written by the calendar job
# in .github/workflows/refresh.yml from biquote.io's free feed.
#
# The snapshot is baked into the markup, so a visitor never requests anything
# from a third party. The browser does two things only: it turns each UTC
# instant into the reader's own clock, and it groups the rows into the
# reader's own days. The server-rendered day rows are the no-JavaScript
# fallback and are grouped in UTC; the script replaces them.
CAL_JSON = os.path.join(ROOT, 'data/calendar.json')

CAL_MONTHS = {
    'en': ['January', 'February', 'March', 'April', 'May', 'June', 'July',
           'August', 'September', 'October', 'November', 'December'],
    'ar': ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو',
           'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر'],
}
CAL_DAYS_SHORT = {
    'en': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
    'ar': ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد'],
}
CAL_MONTHS_SHORT = {
    'en': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
           'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
    'ar': CAL_MONTHS['ar'],
}
CAL_DAYS = {
    'en': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'],
    'ar': ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد'],
}
CAL_MAJOR = ('USD', 'EUR', 'GBP', 'JPY', 'CAD', 'AUD', 'CHF', 'NZD')
CAL_AGENCY = (
    ('bea.gov', 'BEA'), ('bls.gov', 'BLS'), ('census.gov', 'Census'),
    ('dol.gov', 'DoL'), ('eia.gov', 'EIA'), ('treasury.gov', 'Treasury'),
    ('cftc.gov', 'CFTC'), ('ecb.europa.eu', 'ECB'), ('eurostat', 'Eurostat'),
    ('bankofcanada', 'BoC'), ('statcan', 'StatCan'), ('ons.gov.uk', 'ONS'),
    ('stat.go.jp', 'Stat JP'), ('meti.go.jp', 'METI'), ('inegi', 'INEGI'),
    ('rba.gov.au', 'RBA'), ('abs.gov.au', 'ABS'), ('snb.ch', 'SNB'),
    ('boj.or.jp', 'BoJ'), ('bankofengland', 'BoE'), ('stats.gov.cn', 'NBS'),
)


def load_calendar():
    try:
        with open(CAL_JSON, encoding='utf-8') as fh:
            return json.load(fh)
    except (FileNotFoundError, ValueError):
        return None


def cal_dt(s):
    return dt.datetime.fromisoformat(s.replace('Z', '+00:00'))


def cal_day_time(utc, lang):
    """The day and the time on the "next high impact" card. Without the day a
    Wednesday release reads as today's. Rendered in UTC; the page script
    rewrites it in the reader's own zone."""
    d = cal_dt(utc)
    return '%s %d %s %s' % (CAL_DAYS_SHORT[lang][d.weekday()], d.day,
                            CAL_MONTHS_SHORT[lang][d.month - 1], d.strftime('%H:%M'))


def cal_range(first, last, lang):
    m = CAL_MONTHS[lang]
    if first.month == last.month:
        return '%d–%d %s %d' % (first.day, last.day, m[first.month - 1], first.year)
    if first.year == last.year:
        return '%d %s – %d %s %d' % (first.day, m[first.month - 1], last.day,
                                    m[last.month - 1], first.year)
    return '%d %s %d – %d %s %d' % (first.day, m[first.month - 1], first.year,
                                    last.day, m[last.month - 1], last.year)


def cal_stamp(model, lang):
    """The "fetched" stamp, in the page's own language."""
    d = cal_dt(model['fetched_at'])
    if lang == 'en':
        return '%d:%02d GMT, %d %s %d' % (d.hour, d.minute, d.day,
                                          CAL_MONTHS['en'][d.month - 1], d.year)
    return '%d:%02d GMT، %d %s %d' % (d.hour, d.minute, d.day,
                                      CAL_MONTHS['ar'][d.month - 1], d.year)


def cal_agency(url):
    host = re.sub(r'^https?://', '', url or '').split('/')[0].lower()
    for key, label in CAL_AGENCY:
        if key in host:
            return label
    return host[4:] if host.startswith('www.') else host


# The refresh cadence in these sentences (calendar, detail and week pages, both
# languages) must match the dispatch interval in .github/workflows/refresh.yml.
# The page states what the Action does; if the timer changes, this text changes
# in the same commit.
CAL_T = {
    'en': dict(
        crumb=('Home', 'Economic calendar'),
        eyebrow='This week · %s',
        h1='The economic week, in your own time.',
        lede='Every release worth knowing about for the rest of this week, with the print that came in. The times follow your device’s clock, so the page reads the same in Cairo, London or New York, and one press switches them to GMT.',
        next_k='Next high impact',
        series_h='Release pages',
        chip_all='Everything on the page', chip_high='High impact only', cur_all='Any currency',
        th=('Time', 'Cur', 'Event', 'Impact', 'Actual', 'Forecast', 'Previous'),
        today='Today', releases='releases',
        lbl_act='Act', lbl_fc='Fc', lbl_prev='Prev', nofig='no figure',
        imp={'high': 'High', 'medium': 'Med'},
        tz='Times are shown in <b id="tzname">UTC</b>. Your device’s zone by default; GMT to compare with a broker’s server time.',
        tz_aria='Time basis', tz_local='Local time', tz_gmt='GMT',
        noscript='JavaScript is off, so the times below are in UTC and the days are grouped by UTC.',
        nomatch='No release matches that filter.',
        stale='This page has not been updated since %s. It is the last good copy, more than ninety minutes old, so a release below may already have printed and the countdowns are switched off.',
        note=(
            '<b>Where the numbers come from.</b> The calendar is biquote.io’s free feed, pulled every hour by a GitHub Action that rebuilds this page from the saved file. The numbers are baked into the page, so no visitor calls a third party, and each release links to the agency that published it.',
            '<b>What the colour means.</b> Where the direction of a series is known, a print lands green when it is on the strong side of the forecast for the dollar and red when it is on the weak side. Both figures are biquote.io’s own, from the same feed, so the comparison is like for like and no second source is mixed in. Jobless claims and the unemployment rate run the other way: higher is the weaker number. A colour says nothing about what price did next.',
            '<b>If the page stops being rebuilt.</b> The last good copy stays and the stamp above stops moving. Once that copy is more than ninety minutes old the page says so at the top and the countdowns stop, because a countdown running from a frozen snapshot is a guess dressed as a fact. It never shows an empty table.',
            '<b>When a figure is missing.</b> The feed does not always deliver the print for a release it has already timed. Those rows say "no figure" in the Actual column instead of counting down to a moment that has passed, and they stay that way rather than being filled in from somewhere else.',
            '<b>Source and limits.</b> Figures are biquote.io’s, as published; the agency linked in each row is the authority. This page is information, not a trading signal, and it does not predict what a release will do to price.',
        ),
    ),
    'ar': dict(
        crumb=('الرئيسية', 'التقويم الاقتصادي'),
        eyebrow='هذا الأسبوع · %s',
        h1='الأسبوع الاقتصادي، بتوقيتك أنت.',
        lede='كل بيان يستحق الانتباه في بقية هذا الأسبوع، مع الرقم الذي صدر فعلًا. الأوقات تتبع ساعة جهازك، فتقرأ الصفحة نفسها في القاهرة ولندن ونيويورك، وبضغطة واحدة تتحول إلى GMT.',
        next_k='التالي عالي التأثير',
        series_h='صفحات البيانات',
        chip_all='كل ما على الصفحة', chip_high='عالي التأثير فقط', cur_all='كل العملات',
        th=('الوقت', 'العملة', 'الحدث', 'التأثير', 'الفعلي', 'المتوقع', 'السابق'),
        today='اليوم', releases='بيانًا',
        lbl_act='فعلي', lbl_fc='متوقع', lbl_prev='سابق', nofig='لم يصل الرقم',
        imp={'high': 'عالي', 'medium': 'متوسط'},
        tz='الأوقات معروضة بتوقيت <b id="tzname">UTC</b>. توقيت جهازك افتراضيًا، وGMT لمقارنتها بتوقيت خادم الوسيط.',
        tz_aria='أساس التوقيت', tz_local='توقيتك المحلي', tz_gmt='GMT',
        noscript='جافاسكريبت متوقفة، فالأوقات أدناه بتوقيت UTC والأيام مجمَّعة به.',
        nomatch='لا يوجد بيان يطابق هذا الفلتر.',
        stale='لم تُحدَّث هذه الصفحة منذ %s. هذه آخر نسخة سليمة، وأقدم من تسعين دقيقة، فقد يكون بيان أدناه صدر فعلًا، والعدّادات موقوفة.',
        note=(
            '<b>من أين تأتي الأرقام.</b> التقويم من تغذية biquote.io المجانية، تُسحب كل ساعة عبر GitHub Action يعيد بناء هذه الصفحة من الملف المحفوظ. الأرقام مدمجة في الصفحة، فلا يتصل زائر بأي طرف ثالث، وكل بيان يربط بالجهة التي نشرته.',
            '<b>وماذا يعني اللون.</b> حيث يكون اتجاه السلسلة معروفًا، يظهر الرقم أخضر إذا جاء على الجانب القوي من المتوقع بالنسبة للدولار، وأحمر إذا جاء على الجانب الضعيف. والرقمان رقمًا biquote.io من التغذية نفسها، فالمقارنة بينهما صادقة ولا مصدر ثانٍ مخلوط. وطلبات إعانة البطالة ومعدل البطالة يسيران بالعكس: الأعلى هو الأضعف. واللون لا يقول شيئًا عما فعله السعر بعدها.',
            '<b>وإن توقف تحديث الصفحة.</b> تبقى آخر نسخة سليمة، ويتوقف ختم التحديث عن الحركة. وإذا صارت هذه النسخة أقدم من تسعين دقيقة قالت الصفحة ذلك في الأعلى وأوقفت العدّادات، لأن عدّادًا يجري على نسخة متجمدة تخمينٌ في ثوب حقيقة. ولا تظهر الصفحة فارغة أبدًا.',
            '<b>وإذا غاب الرقم.</b> لا تصل التغذية دائمًا برقم البيان الذي حان وقته. وفي هذه الحالات تقول خانة الفعلي «لم يصل الرقم» بدل أن تعدّ إلى وقت مضى، وتبقى كذلك ولا تُملأ من مصدر آخر.',
            '<b>المصدر والحدود.</b> الأرقام من biquote.io كما نُشرت، والجهة المرتبطة في آخر كل سطر هي المرجع. هذه الصفحة معلومة لا إشارة تداول، ولا تتنبأ بما سيفعله السعر بعد الخبر.',
        ),
    ),
}

# One countdown formatter for both pages. Arabic is spelled out and agrees with
# the number (يوم، يومين، 4 أيام، 20 يومًا); English keeps its short units.
COUNT_JS = """
  var AR = loc.indexOf('ar') === 0;
  var PRE = AR ? 'بعد ' : 'in ';
  function arUnit(n, one, two, few, many) {
    if (n === 1) return one;
    if (n === 2) return two;
    if (n <= 10) return n + ' ' + few;
    return n + ' ' + many;
  }
  function unit(n, kind) {
    if (!AR) return n + kind;
    if (kind === 'd') return arUnit(n, 'يوم', 'يومين', 'أيام', 'يومًا');
    if (kind === 'h') return arUnit(n, 'ساعة', 'ساعتين', 'ساعات', 'ساعة');
    return arUnit(n, 'دقيقة', 'دقيقتين', 'دقائق', 'دقيقة');
  }
  function leftShort(ms) {
    var m = Math.max(0, Math.round(ms / 60000));
    if (m >= 1440) return PRE + unit(Math.floor(m / 1440), 'd');
    if (m >= 60) return PRE + unit(Math.floor(m / 60), 'h');
    return PRE + unit(m, 'm');
  }
  function leftLong(ms) {
    var m = Math.max(0, Math.round(ms / 60000)), d = Math.floor(m / 1440),
        h = Math.floor((m % 1440) / 60);
    if (d) return PRE + unit(d, 'd') + (h ? (AR ? ' و' : ' ') + unit(h, 'h') : '');
    if (h) return PRE + unit(h, 'h') + ((m % 60) ? (AR ? ' و' : ' ') + unit(m % 60, 'm') : '');
    return PRE + unit(m, 'm');
  }
"""

CAL_JS = """
(function () {
  var T = {today: '%%TODAY%%', releases: '%%RELEASES%%', nomatch: '%%NOMATCH%%',
           range: %%RANGE%%};
  var loc = '%%LOCALE%%';
%%COUNT%%
  // Which clock the reader wants. Local is the default; GMT is one press away,
  // because a trader compares the release against his broker's server time. The
  // choice is kept in localStorage so it survives moving between pages, and the
  // label under the filters always says which of the two is on screen.
  var MODE = 'local';
  try { if (localStorage.getItem('calTZ') === 'gmt') MODE = 'gmt'; } catch (e) {}
  var DEVICE = 'UTC';
  try { DEVICE = Intl.DateTimeFormat().resolvedOptions().timeZone || DEVICE; } catch (e) {}
  var tz = MODE === 'gmt' ? 'UTC' : DEVICE;
  function fmt(o) {
    try { o.timeZone = tz; return new Intl.DateTimeFormat(loc, o); } catch (e) { return null; }
  }
  var fTime, fDay, fKey, fDayShort, todayKey;
  function buildFormatters() {
    tz = MODE === 'gmt' ? 'UTC' : DEVICE;
    fTime = fmt({hour: '2-digit', minute: '2-digit', hourCycle: 'h23'});
    fDay = fmt({weekday: 'long', day: 'numeric', month: 'long'});
    fKey = new Intl.DateTimeFormat('en-CA', {year: 'numeric', month: '2-digit', day: '2-digit', timeZone: tz});
    todayKey = fKey.format(new Date());
    fDayShort = fmt({weekday: 'short', day: 'numeric', month: 'short'});
  }
  buildFormatters();
  function dayTime(d) {
    var day = fDayShort ? fDayShort.format(d) : '';
    var t = fTime ? fTime.format(d) : '';
    return day ? day + ' ' + t : t;
  }

  var tbody = document.querySelector('.cal tbody');
  if (!tbody) return;
  var rows = Array.prototype.slice.call(tbody.querySelectorAll('tr.ev'));

  function paintTimes() {
    Array.prototype.forEach.call(document.querySelectorAll('time[data-utc]'), function (t) {
      if (!fTime) return;
      var d = new Date(t.getAttribute('data-utc'));
      if (isNaN(d)) return;
      // The table's cells sit under a day heading, so the clock is enough there.
      // The card stands on its own and needs the day with it.
      t.textContent = t.hasAttribute('data-day') ? dayTime(d) : fTime.format(d);
    });
  }
  paintTimes();

  // The switch itself: two chips, the one in force pressed, and the label under
  // them rewritten in the same breath so the reader never has to guess.
  var tzLabel = document.getElementById('tzname');
  function paintZone() {
    if (tzLabel) tzLabel.textContent = MODE === 'gmt' ? 'GMT' : DEVICE;
    Array.prototype.forEach.call(document.querySelectorAll('[data-tz]'), function (b) {
      b.setAttribute('aria-pressed', b.getAttribute('data-tz') === MODE ? 'true' : 'false');
    });
  }
  paintZone();
  Array.prototype.forEach.call(document.querySelectorAll('[data-tz]'), function (b) {
    b.addEventListener('click', function () {
      var want = b.getAttribute('data-tz') === 'gmt' ? 'gmt' : 'local';
      if (want === MODE) return;
      MODE = want;
      try { localStorage.setItem('calTZ', MODE); } catch (e) {}
      buildFormatters();
      paintTimes();
      paintZone();
    });
  });

  // The card says "next high impact". The server picks it from the snapshot's
  // own timestamp, which is the wrong clock once the snapshot is a few hours
  // old, so the card is re-picked here from the rows on the page: the first
  // high impact release still ahead of the reader. When the window holds none,
  // the card is not shown at all rather than naming a release that has gone.
  var card = document.getElementById('nextup');
  if (card) {
    var pick = null;
    rows.forEach(function (r) {
      if (r.getAttribute('data-imp') !== 'high') return;
      var d = new Date(r.getAttribute('data-utc'));
      if (isNaN(d) || d.getTime() <= Date.now()) return;
      if (!pick || d < pick.d) pick = {d: d, iso: r.getAttribute('data-utc'), row: r};
    });
    if (!pick) {
      card.style.display = 'none';
    } else {
      var when = card.querySelector('.when');
      var what = card.querySelector('.what');
      var cd = card.querySelector('.cd');
      var nameCell = pick.row.querySelector('td.name');
      if (when) {
        while (when.firstChild) when.removeChild(when.firstChild);
        var stamp = document.createElement('time');
        stamp.setAttribute('data-utc', pick.iso);
        stamp.textContent = dayTime(pick.d);
        when.appendChild(stamp);
        when.appendChild(document.createTextNode(' \u00b7 ' + pick.row.getAttribute('data-cur')));
      }
      if (what && nameCell) what.innerHTML = nameCell.innerHTML;
      if (cd) cd.setAttribute('data-count', pick.iso);
    }
  }

  // The counts and the week range above the table are written by the server
  // from the whole snapshot, in UTC. The reader's own day decides which rows
  // survive, so both are rewritten here from the rows actually on the page.
  function setNum(id, n) {
    var el = document.getElementById(id);
    if (el) el.textContent = n;
  }
  function rangeText(a, b) {
    function part(d, o) {
      try { o.timeZone = tz; return new Intl.DateTimeFormat(loc, o).format(d); }
      catch (e) { return ''; }
    }
    var d1 = part(a, {day: 'numeric'}), d2 = part(b, {day: 'numeric'});
    var m1 = part(a, {month: 'long'}), m2 = part(b, {month: 'long'});
    var y1 = part(a, {year: 'numeric'}), y2 = part(b, {year: 'numeric'});
    if (m1 === m2 && y1 === y2) return d1 + '\u2013' + d2 + ' ' + m1 + ' ' + y1;
    if (y1 === y2) return d1 + ' ' + m1 + ' \u2013 ' + d2 + ' ' + m2 + ' ' + y1;
    return d1 + ' ' + m1 + ' ' + y1 + ' \u2013 ' + d2 + ' ' + m2 + ' ' + y2;
  }
  (function () {
    var n = 0, high = 0, rel = 0, perCur = {}, first = null, last = null;
    rows.forEach(function (r) {
      var d = new Date(r.getAttribute('data-utc'));
      var key = isNaN(d) ? '' : fKey.format(d);
      if (!key || key < todayKey) return;
      n++;
      if (r.getAttribute('data-imp') === 'high') high++;
      if (r.getAttribute('data-rel') === '1') rel++;
      var c = r.getAttribute('data-cur');
      perCur[c] = (perCur[c] || 0) + 1;
      if (!first) first = d;
      last = d;
    });
    setNum('st-high', high);
    setNum('st-shown', n);
    setNum('st-released', rel);
    var chipAll = document.querySelector('.chip[data-f="imp"][data-v="all"] .n');
    if (chipAll) chipAll.textContent = n;
    var chipHigh = document.querySelector('.chip[data-f="imp"][data-v="high"] .n');
    if (chipHigh) chipHigh.textContent = high;
    Array.prototype.forEach.call(document.querySelectorAll('.chip[data-f="cur"]'), function (b) {
      var v = b.getAttribute('data-v');
      if (v === 'all') return;
      var k = perCur[v] || 0;
      var span = b.querySelector('.n');
      if (span) span.textContent = k;
      b.style.display = k ? '' : 'none';
    });
    var range = document.getElementById('calrange');
    if (range && first && last) range.textContent = T.range.replace('%s', rangeText(first, last));
  })();

  var state = {imp: 'all', cur: 'all'};

  function render() {
    Array.prototype.slice.call(tbody.querySelectorAll('tr.day')).forEach(function (d) { d.remove(); });
    var day = null, head = null, n = 0, shown = 0;
    rows.forEach(function (r) {
      var d = new Date(r.getAttribute('data-utc'));
      var key = isNaN(d) ? '' : fKey.format(d);
      var ok = key && key >= todayKey &&
               (state.imp === 'all' || r.getAttribute('data-imp') === state.imp) &&
               (state.cur === 'all' || r.getAttribute('data-cur') === state.cur);
      r.style.display = ok ? '' : 'none';
      if (!ok) return;
      shown++;
      if (key !== day) {
        if (head) head.querySelector('.cnt').textContent = n + ' ' + T.releases;
        day = key; n = 0;
        head = document.createElement('tr');
        head.className = 'day';
        var td = document.createElement('td');
        td.setAttribute('colspan', '8');
        td.appendChild(document.createTextNode(fDay ? fDay.format(d) : key));
        if (key === todayKey) {
          var s = document.createElement('span');
          s.className = 'today'; s.textContent = T.today;
          td.appendChild(s);
        }
        var c = document.createElement('span');
        c.className = 'cnt';
        td.appendChild(c);
        head.appendChild(td);
        tbody.insertBefore(head, r);
      }
      n++;
    });
    if (head) head.querySelector('.cnt').textContent = n + ' ' + T.releases;
    var empty = document.getElementById('calempty');
    if (empty) empty.className = shown ? 'empty' : 'empty is-on';
  }

  var now = Date.now();
  // A snapshot that stopped moving makes every countdown a guess, so when the
  // page is older than the limit the countdowns stay empty and the page says
  // its age in words instead.
  var staleEl = document.getElementById('stalewarn');
  var fetchedAt = staleEl ? new Date(staleEl.getAttribute('data-fetched')) : null;
  var isStale = !!(fetchedAt && !isNaN(fetchedAt.getTime()) &&
                   (now - fetchedAt.getTime()) > %%STALE_MS%%);
  if (isStale) staleEl.hidden = false;
  if (!isStale) Array.prototype.forEach.call(document.querySelectorAll('[data-count]'), function (c) {
    var d = new Date(c.getAttribute('data-count'));
    if (isNaN(d)) return;
    if (d.getTime() <= now) { c.remove(); return; }
    var left = d.getTime() - now;
    c.textContent = c.hasAttribute('data-long') ? leftLong(left) : leftShort(left);
  });

  Array.prototype.forEach.call(document.querySelectorAll('.chip[data-f]'), function (b) {
    b.addEventListener('click', function () {
      var kind = b.getAttribute('data-f');
      state[kind] = b.getAttribute('data-v');
      Array.prototype.forEach.call(document.querySelectorAll('.chip[data-f="' + kind + '"]'), function (o) {
        o.setAttribute('aria-pressed', String(o === b));
      });
      render();
    });
  });

  render();
})();
"""


def cal_table(lang, T, shown, fetched_at=None):
    """The table, with the day rows the server can group in UTC. The script
    replaces those with the reader's own days."""
    out = ['<table class="cal"><thead><tr>']
    for i, h in enumerate(T['th']):
        cls = ' class="num"' if i >= 4 else ''
        out.append('<th%s>%s</th>' % (cls, esc(h)))
    out.append('<th></th></tr></thead><tbody>')

    groups = []
    for r in shown:
        d = cal_dt(r['utc'])
        if not groups or groups[-1][0] != d.date():
            groups.append((d.date(), []))
        groups[-1][1].append(r)

    for day, rows in groups:
        label = '%s %d %s' % (CAL_DAYS[lang][day.weekday()], day.day, CAL_MONTHS[lang][day.month - 1])
        out.append('<tr class="day" data-day="%s"><td colspan="8">%s'
                   '<span class="cnt">%d %s</span></td></tr>'
                   % (day.isoformat(), esc(label), len(rows), esc(T['releases'])))
        for r in rows:
            d = cal_dt(r['utc'])
            pending = not r['released']
            # A release whose time has passed and for which the feed delivered
            # no figure is not "upcoming". It is a print we do not have, and the
            # row says so instead of counting down to a moment already gone.
            overdue = bool(pending and fetched_at and
                           d < cal_dt(fetched_at) - dt.timedelta(minutes=15))
            utc = r['utc']
            imp = r['imp'] if r['imp'] in ('high', 'medium') else 'medium'
            src = r.get('source') or ''
            cur_ev = cal_by_id().get(r.get('id') or '')
            name_cell = cal_name_html(lang, r, cur_ev)
            if cur_ev:
                name_cell = '<a class="evn" href="%s/">%s</a>' % (esc(cur_ev['slug']), name_cell)
            sur = cal_surprise(r, cur_ev)
            out.append(
                '<tr class="ev" data-utc="%s" data-imp="%s" data-cur="%s" data-rel="%d">'
                % (utc, imp, esc(r['cur']), 1 if r['released'] else 0) +
                '<td class="t"><time data-utc="%s">%s</time>' % (utc, d.strftime('%H:%M')) +
                ('<small data-count="%s"></small>' % utc if pending and not overdue else '') + '</td>' +
                '<td class="c"><span class="cur">%s</span></td>' % esc(r['cur']) +
                '<td class="n name">%s</td>' % name_cell +
                '<td class="i"><span class="imp imp-%s">%s</span></td>' % (imp[0], esc(T['imp'][imp])) +
                '<td class="num act%s" data-l="%s">%s</td>' % (
                    (' pending' if pending and not overdue else '') + (' overdue' if overdue else '') + (' sur-%s' % sur if sur else ''),
                    esc(T['lbl_act']),
                    ('<span class="nofig">%s</span>' % esc(T['nofig'])) if overdue
                    else ('<bdi dir="ltr">%s</bdi>' % esc(r['actual']) if r['actual'] else '\u2014')) +
                '<td class="num" data-l="%s">%s</td>' % (
                    esc(T['lbl_fc']),
                    '<bdi dir="ltr">%s</bdi>' % esc(r['forecast']) if r['forecast'] else '\u2014') +
                '<td class="num" data-l="%s">%s</td>' % (
                    esc(T['lbl_prev']),
                    '<bdi dir="ltr">%s</bdi>' % esc(r['previous']) if r['previous'] else '\u2014') +
                '<td class="s">%s</td>' % (
                    '<a class="src" href="%s" target="_blank" rel="noopener noreferrer">'
                    '<bdi dir="ltr">%s</bdi></a>'
                    % (esc(src), esc(cal_agency(src))) if src else '') +
                '</tr>')
    out.append('</tbody></table>')
    return ''.join(out)


def build_calendar_page(lang, depth):
    model = load_calendar()
    if not model or not model.get('events'):
        return None
    T = CAL_T[lang]
    events = model['events']
    shown = [r for r in events if r['imp'] in ('high', 'medium')]
    if not shown:
        return None
    high = [r for r in shown if r['imp'] == 'high']
    curs = collections.Counter(r['cur'] for r in shown)
    major = [c for c in CAL_MAJOR if c in curs]
    # The label has to describe the table under it. The server renders every row
    # in the snapshot, so the range spans every row here; the page script
    # rewrites it to the rows the reader's own day keeps.
    first, last = cal_dt(shown[0]['utc']), cal_dt(shown[-1]['utc'])
    released = sum(1 for r in shown if r['released'])
    nxt = next((r for r in high if cal_dt(r['utc']) > cal_dt(model['fetched_at'])), None)

    # The three counts carry an id so the page script can keep them equal to the
    # rows the reader can actually see: the server counts every row in the
    # snapshot, and the script drops the ones before the reader's own today.
    stats = [
        ('st-high', len(high), 'high impact' if lang == 'en' else 'أحداث عالية التأثير'),
        ('st-shown', len(shown), 'on the page' if lang == 'en' else 'على الصفحة'),
        ('st-released', released, 'already released' if lang == 'en' else 'صدرت بالفعل'),
    ]
    stats_html = ''.join('<li><span id="%s">%d</span> %s</li>' % (sid, n, esc(lbl))
                         for sid, n, lbl in stats)
    stats_html += '<li>%s %s</li>' % ('fetched' if lang == 'en' else 'محدَّث',
                                      esc(cal_stamp(model, lang)))

    chips = (
        '<button type="button" class="chip" data-f="imp" data-v="all" aria-pressed="true">%s<span class="n">%d</span></button>'
        '<button type="button" class="chip" data-f="imp" data-v="high" aria-pressed="false">%s<span class="n">%d</span></button>'
        % (esc(T['chip_all']), len(shown), esc(T['chip_high']), len(high)))
    cur_chips = ('<button type="button" class="chip" data-f="cur" data-v="all" aria-pressed="true">%s</button>' % esc(T['cur_all'])) + \
        ''.join('<button type="button" class="chip" data-f="cur" data-v="%s" aria-pressed="false">%s<span class="n">%d</span></button>'
                % (c, c, curs[c]) for c in major)

    # The clock the times are read in: the reader's own (the default) or GMT, for
    # comparing against a broker's server time. Two chips, the same shape as the
    # filters above them; the page script presses the right one and remembers it.
    tz_chips = (
        '<button type="button" class="chip" data-tz="local" aria-pressed="true">%s</button>'
        '<button type="button" class="chip" data-tz="gmt" aria-pressed="false">%s</button>'
        % (esc(T['tz_local']), esc(T['tz_gmt'])))

    next_html = ''
    if nxt:
        d = cal_dt(nxt['utc'])
        next_html = (
            '<div class="nextup" id="nextup">'
            '<div><div class="who">%s</div><div class="when">'
            '<time data-utc="%s" data-day>%s</time> · %s</div></div>'
            '<div class="what">%s</div>'
            '<div class="cd" data-count="%s" data-long></div>'
            '</div>') % (esc(T['next_k']), nxt['utc'], esc(cal_day_time(nxt['utc'], lang)),
                         esc(nxt['cur']),
                         cal_name_html(lang, nxt, cal_by_id().get(nxt.get('id') or '')), nxt['utc'])

    # The hub has to link the twenty detail pages or they are orphans: a row
    # only carries its link when that release happens to fall inside the
    # snapshot's seven days, which most of them do not. This is the standing
    # route into them, in the page's own language.
    series = cal_curated()
    series_html = ''
    if series:
        links = ''.join(
            '<li><a href="%s/">%s</a></li>'
            % (esc(e['slug']), esc((e.get(lang) or {}).get('name') or e['en']['name']))
            for e in series)
        series_html = ('<nav class="cal-series" aria-label="%s">'
                       '<p class="muted">%s</p><ul class="pairs">%s</ul></nav>'
                       % (esc(T['series_h']), esc(T['series_h']), links))

    notes = ''.join('<p>%s</p>' % p for p in T['note'])
    stale_html = ('<p class="stale-note" id="stalewarn" data-fetched="%s" hidden>%s</p>'
                  % (model['fetched_at'], esc(T['stale'] % cal_stamp(model, lang))))
    js = (CAL_JS.replace('%%TODAY%%', T['today']).replace('%%RELEASES%%', T['releases'])
          .replace('%%NOMATCH%%', T['nomatch']).replace('%%COUNT%%', COUNT_JS)
          .replace('%%RANGE%%', json.dumps(T['eyebrow']))
          .replace('%%STALE_MS%%', str(SNAPSHOT_STALE_MS))
          .replace('%%LOCALE%%', 'en-GB' if lang == 'en' else 'ar-u-nu-latn'))

    body = (
        '<section class="page-head"><div class="wrap">'
        '<p class="crumbs"><a href="%s">%s</a><span aria-hidden="true">/</span><span>%s</span></p>'
        '<p class="eyebrow" id="calrange">%s</p><h1>%s</h1><p class="lede">%s</p>'
        '<ul class="stats">%s</ul></div></section>'
        '<div class="wrap">%s%s'
        '<div class="filters"><div class="filter-in">'
        '<div class="chips">%s</div><div class="chips cal-cur">%s</div>'
        '<div class="cal-clock"><div class="chips cal-tzpick" role="group" aria-label="%s">%s</div>'
        '<p class="muted cal-tz">%s</p></div></div></div>'
        '%s%s<div class="empty" id="calempty"><p>%s</p></div>'
        '<noscript><p class="cal-noscript">%s</p></noscript>'
        '<div class="foot-note">%s</div>'
        '</div>') % (
            href(lang, '', depth), esc(T['crumb'][0]), esc(T['crumb'][1]),
            esc(T['eyebrow'] % cal_range(first, last, lang)),
            esc(T['h1']), esc(T['lede']), stats_html, stale_html, next_html,
            chips, cur_chips, esc(T['tz_aria']), tz_chips, T['tz'],
            cal_table(lang, T, shown, model.get('fetched_at')), series_html,
            esc(T['nomatch']), esc(T['noscript']), notes)

    title = '%s — %s' % (T['h1'], 'Samir Arman' if lang == 'en' else 'سمير أرمان')
    desc = T['lede']
    path = prefix(lang) + 'calendar/index.html'
    html_out = head(lang, depth, title, desc, page_class='page-calendar', sheet='catalogue',
                    path=path)
    html_out += header(lang, depth, current='calendar', page='calendar/index.html')
    html_out += body
    html_out += '</main>'
    html_out += footer(lang, depth)
    html_out += '<script>%s</script>\n</body>\n</html>\n' % js
    return html_out


# ---------------------------------------------------------------- one release
# /calendar/<slug>/ and /ar/calendar/<slug>/: the page behind one row.
# The prose is written and checked by hand in data/calendar_events.json, one
# entry per series, English and Arabic written separately. The build adds the
# numbers: the next print, the prints we hold, and the beat or miss colour.
CAL_EVENTS = os.path.join(ROOT, 'data/calendar_events.json')
CAL_HISTORY = os.path.join(ROOT, 'data/calendar_history.json')
CAL_AR_NAMES = os.path.join(ROOT, 'data/calendar_ar_names.json')
_CURATED = None
_HISTORY = None


def cal_curated():
    global _CURATED
    if _CURATED is None:
        try:
            model = json.load(open(CAL_EVENTS, encoding='utf-8'))
            _CURATED = [e for e in model.get('events', [])
                        if e.get('slug') and e.get('id') and e.get('en') and e.get('ar')]
        except (FileNotFoundError, ValueError):
            _CURATED = []
    return _CURATED


def cal_by_id():
    return {e['id']: e for e in cal_curated()}


def cal_history():
    global _HISTORY
    if _HISTORY is None:
        try:
            _HISTORY = json.load(open(CAL_HISTORY, encoding='utf-8'))
        except (FileNotFoundError, ValueError):
            _HISTORY = {}
    return _HISTORY


_AR_NAMES = None


def cal_ar_names():
    """Arabic names for the rows that are not among the twenty curated series,
    keyed by the feed's own event id so an upstream rename cannot break them."""
    global _AR_NAMES
    if _AR_NAMES is None:
        try:
            _AR_NAMES = json.load(open(CAL_AR_NAMES, encoding='utf-8')).get('names') or {}
        except (FileNotFoundError, ValueError):
            _AR_NAMES = {}
    return _AR_NAMES


def cal_name_html(lang, row, cur_ev=None):
    """A row's name in the page's language. The twenty curated series carry
    their own Arabic; every other row takes its Arabic from the names file. A
    row with no Arabic name keeps the feed's English rather than an invented
    one, and a name that is a transliteration or keeps an abbreviation carries
    the English underneath it."""
    if cur_ev and (cur_ev.get(lang) or {}).get('name'):
        return esc(cur_ev[lang]['name'])
    en = row.get('name') or ''
    if lang != 'ar':
        return '<bdi dir="ltr">%s</bdi>' % esc(en)
    ent = cal_ar_names().get(row.get('id') or '') or {}
    ar = ent.get('ar')
    if not ar:
        return '<bdi dir="ltr">%s</bdi>' % esc(en)
    out = esc(ar)
    if ent.get('en'):
        out += '<small class="nm-en"><bdi dir="ltr">%s</bdi></small>' % esc(en)
    return out


def cal_surprise(row, ev):
    """Green when the print lands on the strong side of the forecast for the
    dollar, red on the weak side. Both figures are biquote's own, from the same
    series, so the comparison is like for like. None when we cannot say."""
    if not ev or ev.get('dir') not in ('up-good', 'up-bad'):
        return None
    a, f = row.get('a'), row.get('f')
    if a is None or f is None:
        return None
    if a == f:
        return 'flat'
    up = a > f
    if ev['dir'] == 'up-bad':
        up = not up
    return 'up' if up else 'down'


def cal_print_date(utc, lang):
    d = cal_dt(utc)
    return '%d %s %d' % (d.day, CAL_MONTHS[lang][d.month - 1], d.year)


EV_T = {
    'en': dict(
        crumb=('Home', 'Economic calendar'),
        k_measures='What it measures',
        k_why='Why it moves gold and the dollar',
        k_pairs='The pairs it hits hardest',
        k_prints='The last prints',
        k_ea='Which of these EAs it matters for',
        th=('Released', 'Actual', 'Forecast', 'Previous', 'Source'),
        next_k='Next print',
        none_soon='No print of this series in the next seven days.',
        no_prints='The feed has not released a print of this series since this page started keeping them.',
        keep='This page keeps the last six prints it sees. The feed returns three released prints per series, so the table fills as the months pass and never shows a print it did not receive.',
        imp={'high': 'high impact', 'medium': 'medium impact'},
        stale='This page has not been updated since %s. It is the last good copy, more than ninety minutes old: a print may have landed since, and the countdown is switched off.',
        note=(
            '<b>Where these numbers come from.</b> The actual and the forecast in this table are both biquote.io figures, for the same series, from the same feed. That is what makes the comparison between them honest: the forecast is not borrowed from another calendar, and no second source is mixed in.',
            '<b>What the colour means.</b> Green is a print on the strong side of the forecast for the dollar, red on the weak side. For jobless claims a higher number is the weaker one, so the colour runs the other way. It says nothing about what price did next, and it is not a forecast of the next print.',
            '<b>How the page stays current.</b> A GitHub Action rebuilds it every hour from the saved feed, so no visitor calls a third party. If the rebuild stops, the page keeps its last good copy and says so at the top.',
            '<b>Source and limits.</b> Figures are biquote.io’s, as published; the agency linked in each row is the authority for that figure. This page is information, not a trading signal.',
        ),
    ),
    'ar': dict(
        crumb=('الرئيسية', 'التقويم الاقتصادي'),
        k_measures='ماذا يقيس',
        k_why='لماذا يحرّك الذهب والدولار',
        k_pairs='أكثر الأزواج تأثرًا به',
        k_prints='آخر الأرقام',
        k_ea='أي المستشارات يهمها هذا البيان',
        th=('صدر في', 'الفعلي', 'المتوقع', 'السابق', 'المصدر'),
        next_k='البيان القادم',
        none_soon='لا يوجد بيان لهذه السلسلة في الأيام السبعة القادمة.',
        no_prints='لم تصدر هذه التغذية رقمًا لهذه السلسلة منذ أن بدأت الصفحة تحفظها.',
        keep='تحفظ الصفحة آخر ستة أرقام تراها. والتغذية ترجع ثلاثة أرقام صادرة لكل سلسلة، فالجدول يكتمل مع الشهور ولا يعرض رقمًا لم يصله.',
        imp={'high': 'عالي التأثير', 'medium': 'متوسط التأثير'},
        stale='لم تُحدَّث هذه الصفحة منذ %s. هذه آخر نسخة سليمة، وأقدم من تسعين دقيقة: قد يكون رقم صدر منذ ذلك الحين، والعدّاد موقوف.',
        note=(
            '<b>من أين تأتي هذه الأرقام.</b> الفعلي والمتوقع في هذا الجدول رقمًا biquote.io، للسلسلة نفسها، من التغذية نفسها. وهذا ما يجعل المقارنة بينهما صادقة: المتوقع ليس مستعارًا من تقويم آخر، ولا مصدر ثانٍ مخلوط هنا.',
            '<b>وماذا يعني اللون.</b> الأخضر رقم على الجانب القوي من المتوقع بالنسبة للدولار، والأحمر على الجانب الضعيف. وفي طلبات إعانة البطالة الرقم الأعلى هو الأضعف، فينعكس اللون. واللون لا يقول شيئًا عما فعله السعر بعدها، وليس توقعًا للرقم القادم.',
            '<b>وكيف تبقى الصفحة محدثة.</b> يعيد GitHub Action بناءها كل ساعة من التغذية المحفوظة، فلا يتصل زائر بأي طرف ثالث. وإن توقف البناء بقيت آخر نسخة سليمة وقالت ذلك في الأعلى.',
            '<b>المصدر والحدود.</b> الأرقام من biquote.io كما نُشرت، والجهة المرتبطة في كل سطر هي المرجع في رقمه. هذه الصفحة معلومة لا إشارة تداول.',
        ),
    ),
}

# One clock for the detail pages: the next print in the reader's own zone and
# how long is left, using the same countdown formatter as the calendar.
EV_JS = """
(function () {
  var loc = '%%LOCALE%%';
  var tz = 'UTC';
  try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || tz; } catch (e) {}
%%COUNT%%
  var tzn = document.getElementById('tzname');
  if (tzn) tzn.textContent = tz;
  var staleEl = document.getElementById('stalewarn');
  var fetchedAt = staleEl ? new Date(staleEl.getAttribute('data-fetched')) : null;
  var isStale = !!(fetchedAt && !isNaN(fetchedAt.getTime()) &&
                   (Date.now() - fetchedAt.getTime()) > %%STALE_MS%%);
  if (isStale) staleEl.hidden = false;
  var els = document.querySelectorAll('[data-utc]');
  for (var i = 0; i < els.length; i++) {
    var el = els[i], d = new Date(el.getAttribute('data-utc'));
    if (isNaN(d.getTime())) continue;
    if (el.hasAttribute('data-count')) { if (!isStale) el.textContent = leftLong(d - Date.now()); continue; }
    try {
      el.textContent = new Intl.DateTimeFormat(loc, {weekday: 'short', day: 'numeric', month: 'short',
        hour: '2-digit', minute: '2-digit', hourCycle: 'h23', timeZone: tz}).format(d);
    } catch (e) {}
  }
})();
"""


def ev_next(ev, model):
    """The next scheduled print: the snapshot first, then the date the history
    call reported for a series whose next print is outside the snapshot window."""
    if model:
        now = cal_dt(model['fetched_at'])
        for r in model.get('events') or []:
            if r.get('id') == ev['id'] and cal_dt(r['utc']) > now:
                return r
    nxt = (cal_history().get('next') or {}).get(ev['id'])
    if nxt and nxt.get('utc'):
        # The stored date is only rewritten when the history call sees a print
        # ahead of it, so a series that has stopped reporting keeps whatever
        # date it last had. A date already behind the snapshot is not a next
        # print: the page says it has none rather than showing a past day.
        if model and cal_dt(nxt['utc']) <= cal_dt(model['fetched_at']):
            return None
        return {'utc': nxt['utc'], 'forecast': nxt.get('forecast')}
    return None


def ev_prints(ev, limit=6):
    rows = (cal_history().get('series') or {}).get(ev['id']) or []
    rows = [r for r in rows if r.get('released')]
    rows.sort(key=lambda r: r['utc'], reverse=True)
    return rows[:limit]


def build_event_page(lang, depth, ev):
    T = EV_T[lang]
    txt = ev[lang]
    model = load_calendar()
    by_id = cal_by_id()
    hist = cal_history()
    prints = ev_prints(ev)
    nxt = ev_next(ev, model)

    name = txt['name']
    # Every series with a page here is a high impact one; the snapshot refines
    # it when the row is inside the window it keeps.
    impact = 'high'
    for r in (model or {}).get('events') or []:
        if r.get('id') == ev['id'] and r.get('imp') in ('high', 'medium'):
            impact = r['imp']
            break
    head_meta = [m for m in (ev.get('cur') or '', T['imp'][impact]) if m]
    meta_html = ' · '.join('<bdi dir="ltr">%s</bdi>' % esc(m) if re.match(r'^[A-Z]{3}$', m) else esc(m)
                           for m in head_meta)

    if nxt:
        d = cal_dt(nxt['utc'])
        next_html = ('<div class="nextup"><div><div class="who">%s</div>'
                     '<div class="when"><time data-utc="%s">%s</time></div></div>'
                     '<div class="cd" data-utc="%s" data-count></div></div>'
                     % (esc(T['next_k']), nxt['utc'], esc(d.strftime('%Y-%m-%d %H:%M')),
                        nxt['utc']))
    else:
        next_html = '<p class="muted ev-none">%s</p>' % esc(T['none_soon'])

    pairs = ''.join('<li><bdi dir="ltr">%s</bdi></li>' % esc(p) for p in txt.get('pairs') or [])

    if prints:
        rows = []
        for r in prints:
            sur = cal_surprise(r, ev)
            cls = ' class="act sur-%s"' % sur if sur else ' class="act"'
            rows.append(
                '<tr><td class="d">%s</td>'
                '<td%s data-l="%s"><bdi dir="ltr">%s</bdi></td>'
                '<td class="num" data-l="%s"><bdi dir="ltr">%s</bdi></td>'
                '<td class="num" data-l="%s"><bdi dir="ltr">%s</bdi></td>'
                '<td class="s">%s</td></tr>'
                % (esc(cal_print_date(r['utc'], lang)), cls, esc(T['th'][1]),
                   esc(r['actual'] or '—'), esc(T['th'][2]),
                   esc(r['forecast'] or '—'), esc(T['th'][3]),
                   esc(r['previous'] or '—'),
                   ('<a class="src" href="%s" target="_blank" rel="noopener noreferrer">'
                    '<bdi dir="ltr">%s</bdi></a>' % (esc(r['source']), esc(cal_agency(r['source'])))
                    if r.get('source') else '')))
        prints_html = ('<table class="prints"><thead><tr>%s</tr></thead><tbody>%s</tbody></table>'
                       % (''.join('<th%s>%s</th>' % (' class="num"' if i in (2, 3) else '', esc(h))
                                  for i, h in enumerate(T['th'])), ''.join(rows)))
    else:
        prints_html = '<p class="muted">%s</p>' % esc(T['no_prints'])

    stale = ''
    if model:
        stale = ('<p class="stale-note" id="stalewarn" data-fetched="%s" hidden>%s</p>'
                 % (model['fetched_at'], esc(T['stale'] % cal_stamp(model, lang))))

    notes = ''.join('<p>%s</p>' % p for p in T['note'])

    body = (
        '<section class="page-head"><div class="wrap">'
        '<p class="crumbs"><a href="%s">%s</a><span aria-hidden="true">/</span>'
        '<a href="%s">%s</a><span aria-hidden="true">/</span><span>%s</span></p>'
        '<p class="eyebrow">%s</p><h1>%s</h1>'
        '%s'
        '</div></section>'
        '<div class="wrap">%s'
        '<section class="ev-sec"><h2>%s</h2><p>%s</p></section>'
        '<section class="ev-sec"><h2>%s</h2><p>%s</p></section>'
        '<section class="ev-sec"><h2>%s</h2><ul class="pairs">%s</ul><p class="muted">%s</p></section>'
        '<section class="ev-sec"><h2>%s</h2>%s<p class="muted prints-note">%s</p></section>'
        '<section class="ev-sec"><h2>%s</h2><p>%s</p></section>'
        '<div class="foot-note">%s</div>'
        '</div>') % (
            href(lang, '', depth), esc(T['crumb'][0]),
            href(lang, 'calendar/', depth), esc(T['crumb'][1]), esc(name),
            meta_html, esc(name),
            ('<p class="ev-alt"><bdi dir="ltr">%s</bdi></p>' % esc(ev['en']['name'])) if lang == 'ar' else '',
            stale + next_html,
            esc(T['k_measures']), esc(txt['measures']),
            esc(T['k_why']), esc(txt['why']),
            esc(T['k_pairs']), pairs, esc(txt.get('pairs_note') or ''),
            esc(T['k_prints']), prints_html, esc(T['keep']),
            esc(T['k_ea']), esc(txt['ea']), notes)

    js = (EV_JS.replace('%%COUNT%%', COUNT_JS)
          .replace('%%STALE_MS%%', str(SNAPSHOT_STALE_MS))
          .replace('%%LOCALE%%', 'en-GB' if lang == 'en' else 'ar-u-nu-latn'))
    title = '%s — %s' % (name, 'Samir Arman' if lang == 'en' else 'سمير أرمان')
    path = prefix(lang) + 'calendar/%s/index.html' % ev['slug']
    out = head(lang, depth, title, txt['measures'][:150], page_class='page-calendar',
               sheet='catalogue', path=path)
    out += header(lang, depth, current='calendar', page='calendar/%s/index.html' % ev['slug'])
    out += body
    out += '</main>'
    out += footer(lang, depth)
    out += '<script>%s</script>\n</body>\n</html>\n' % js
    return out


# ---------------------------------------------------------------- the week
# /week/ and /ar/week/: a short briefing on what a release week does to an EA.
#
# The rule this page keeps: every sentence about behaviour is mechanism, true
# in any week, and nobody has to touch it. Every figure and every count is
# computed from the same snapshot the calendar uses, so the page stays true on
# its own. No sentence on it says anything about this particular week.

WEEK_T = {
    'en': dict(
        crumb=('Home', 'The week'),
        eyebrow='A weekly briefing, not a calendar',
        h1='What the week does to your EA.',
        lede='The releases that move gold, and what a print in the same minute does to a grid or a hedge basket. The times follow your device’s clock.',
        stat_up='%s still to come',
        stat_cluster='%s of them in the same minute',
        stat_stale='fetched %s',
        verdict_none='No high-impact releases left in this snapshot.',
        verdict_plain='%s still to come this week.',
        verdict_cluster='%s still to come this week, and %s of them land in the same minute.',
        verdict_note='The rest of this page is about the mechanism, not the forecast: what these EAs do in the seconds around a release, and the cheapest change that stops them doing it.',
        numbers='Three numbers from the week',
        numbers_note='As the feed published them. The agency that issued each figure is linked on the card.',
        mech_h='A grid and a hedge are not the same animal around a release.',
        mech=[
            'A grid EA that opens a trade every twenty points opens three of them in the seconds around a release, because the price covers the distance in one move instead of twenty steps. That is not a fault in the EA. It is the EA doing what it was told, in conditions its backtest rarely contains. A hedge basket behaves differently: a hedge survives a candle, a grid does not survive a gap. And the spread widens before the release and stays wide after it, so the entry is worse than the price on the chart and worse than the test assumed.',
            'A time filter that stops new entries a few minutes before a release, and for a few minutes after, is the cheapest change you can make to any of these EAs. It is a few lines of MQL, and it takes out of the test the trades nobody can explain afterwards. It does not turn a losing strategy into a winning one, and it does not fix bad settings. It removes what was never in the test.',
        ],
        still='Still to come',
        tz='Times in <b id="tzname">UTC</b>, your device’s zone, not the server’s.',
        th=('Time', 'Cur', 'Release', 'Forecast', 'Previous'),
        none='No high-impact release is left in this snapshot.',
        next_k='Next high impact',
        released='released',
        due='due',
        prev='previous',
        fc='forecast',
        act='actual',
        stale='This page has not been updated since %s, so the figures below may be behind.',
        note=(
            '<b>Where the numbers come from.</b> The same free feed as the calendar, biquote.io, pulled every hour by a GitHub Action that rebuilds this page from the saved file. The figures are baked into the page, so no visitor calls a third party, and every one links to the agency that published it.',
            '<b>What is written and what is computed.</b> The verdict, the three numbers and the table are computed from the snapshot and change with it. The paragraphs about how these EAs behave are mechanism: they are true in any week and are not a comment on this one.',
            '<b>What it does not do.</b> It does not colour the figures, because a week is not a trade: the calendar page carries the colour, against biquote.io’s own forecast, and this page keeps actual, forecast and previous side by side. It is not a trading signal, it does not predict what a release will do to price, and nothing here promises a profit.',
            '<b>Source and limits.</b> Figures are biquote.io’s, as published; the agency linked in each row is the authority. The feed has no SLA. If the rebuild stops, this page keeps its last good snapshot and says so at the top.',
        ),
    ),
    'ar': dict(
        crumb=('الرئيسية', 'الأسبوع'),
        eyebrow='قراءة أسبوعية، لا تقويم',
        h1='ماذا يفعل الأسبوع بمستشارك؟',
        lede='البيانات التي تحرّك الذهب، وما تفعله بيانات تصدر في الدقيقة نفسها بشبكة أو بسلة هيدج. الأوقات تتبع ساعة جهازك.',
        stat_up='%s',
        stat_cluster='%s منها في الدقيقة نفسها',
        stat_stale='محدَّث %s',
        verdict_none='لا أحداث عالية التأثير باقية في هذه النسخة.',
        verdict_plain='باقي هذا الأسبوع %s.',
        verdict_cluster='باقي هذا الأسبوع %s، و%s منها في الدقيقة نفسها.',
        verdict_note='بقية الصفحة عن الميكانيكا لا عن التوقع: ماذا تفعل هذه المستشارات في الثواني المحيطة بالبيانات، وأرخص تعديل يمنعها من ذلك.',
        numbers='ثلاثة أرقام من الأسبوع',
        numbers_note='كما نشرتها التغذية. الجهة التي أصدرت كل رقم مرتبطة على البطاقة.',
        mech_h='الشبكة والهيدج ليسا الشيء نفسه حول البيانات.',
        mech=[
            'المستشار الذي يفتح صفقة كل عشرين نقطة يفتح ثلاثًا في الثواني المحيطة بالبيانات، لأن السعر يقطع المسافة في حركة واحدة لا في عشرين خطوة. هذا ليس عيبًا في المستشار، بل هو ينفّذ ما طُلب منه في ظروف قلّما يحضرها اختباره. والهيدج يختلف: الهيدج ينجو من الشمعة، والشبكة لا تنجو من الفجوة. والسبريد يتّسع قبل البيانات ويبقى واسعًا بعدها، فيصبح الدخول أسوأ من السعر الذي على الشارت، وأسوأ مما افترضه الاختبار.',
            'وفلتر زمني يوقف الدخول الجديد قبل البيانات بدقائق وبعدها بدقائق هو أرخص تعديل في أي مستشار من هذه: بضعة أسطر من MQL، ويحذف من الاختبار صفقات لا يستطيع أحد تفسيرها بعدها. لا يجعل الاستراتيجية الخاسرة تكسب، ولا يصلح إعدادات خاطئة، لكنه يحذف ما لم يكن في الاختبار أصلًا.',
        ],
        still='ما بقي',
        tz='الأوقات بتوقيت <b id="tzname">UTC</b>، توقيت جهازك، لا توقيت الخادم.',
        th=('الوقت', 'العملة', 'البيان', 'المتوقع', 'السابق'),
        none='لا يوجد بيان عالي التأثير باقٍ في هذه النسخة.',
        next_k='التالي عالي التأثير',
        released='صدر',
        due='متوقع',
        prev='سابق',
        fc='متوقع',
        act='فعلي',
        stale='لم تُحدَّث هذه الصفحة منذ %s، فالأرقام أدناه قد تكون متأخرة.',
        note=(
            '<b>من أين تأتي الأرقام.</b> نفس التغذية المجانية التي يستخدمها التقويم، biquote.io، تُسحب كل ساعة عبر GitHub Action يعيد بناء هذه الصفحة من الملف المحفوظ. الأرقام مدمجة في الصفحة، فلا يتصل زائر بأي طرف ثالث، وكل رقم مرتبط بالجهة التي نشرته.',
            '<b>ما هو مكتوب وما هو محسوب.</b> الحكم والأرقام الثلاثة والجدول محسوبة من النسخة وتتغيّر معها. الفقرتان عن سلوك هذه المستشارات ميكانيكا: صحيحتان في أي أسبوع، وليستا تعليقًا على هذا الأسبوع.',
            '<b>وما لا تفعله.</b> لا تُلوّن الأرقام، لأن الأسبوع ليس صفقة: صفحة التقويم هي التي تحمل اللون، مقابل توقع biquote.io نفسه، وهذه الصفحة تبقي الفعلي والمتوقع والسابق جنبًا إلى جنب. ليست إشارة تداول، ولا تتنبأ بما سيفعله السعر بعد البيانات، ولا شيء فيها يوعد بربح.',
            '<b>المصدر والحدود.</b> الأرقام من biquote.io كما نُشرت، والجهة المرتبطة في كل سطر هي المرجع. لا يوجد التزام بحدود الخدمة في التغذية. وإن توقف البناء، احتفظت الصفحة بآخر نسخة سليمة وقالت ذلك في أعلاها.',
        ),
    ),
}

WEEK_JS = """
(function () {
  var loc = '%%LOCALE%%';
  var tz = 'UTC';
  try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || tz; } catch (e) {}
%%COUNT%%
  var el = document.getElementById('tzname');
  if (el) el.textContent = tz;
  function fmt(o) {
    try { o.timeZone = tz; return new Intl.DateTimeFormat(loc, o); } catch (e) { return null; }
  }
  var fTime = fmt({hour: '2-digit', minute: '2-digit', hourCycle: 'h23'});
  var fDay = fmt({weekday: 'short', day: 'numeric', month: 'short'});
  Array.prototype.forEach.call(document.querySelectorAll('time[data-utc]'), function (t) {
    var d = new Date(t.getAttribute('data-utc'));
    if (isNaN(d) || !fTime) return;
    t.textContent = fTime.format(d);
    var s = t.parentNode.querySelector('small');
    if (s && fDay) s.textContent = fDay.format(d);
  });
  var now = Date.now();
  var stale = document.getElementById('stalewarn');
  var at = stale ? new Date(stale.getAttribute('data-fetched')) : null;
  var isStale = !!(at && !isNaN(at.getTime()) && (now - at.getTime()) > %%STALE_MS%%);
  if (isStale) stale.hidden = false;
  if (!isStale) Array.prototype.forEach.call(document.querySelectorAll('[data-count]'), function (c) {
    var d = new Date(c.getAttribute('data-count'));
    if (isNaN(d)) return;
    if (d.getTime() <= now) { c.remove(); return; }
    var left = d.getTime() - now;
    c.textContent = c.hasAttribute('data-long') ? leftLong(left) : leftShort(left);
  });
})();
"""

# How old a snapshot may be before a page stops trusting its own countdowns.
SNAPSHOT_STALE_MS = 90 * 60 * 1000
WEEK_STALE_MS = SNAPSHOT_STALE_MS


def ar_events(n):
    """The whole phrase, so the number and its noun agree: حدث واحد، حدثان،
    3 أحداث، 15 حدثًا."""
    if n == 1:
        return 'حدث واحد عالي التأثير'
    if n == 2:
        return 'حدثان عاليا التأثير'
    if 3 <= n <= 10:
        return '%d أحداث عالية التأثير' % n
    return '%d حدثًا عالي التأثير' % n


def week_count(lang, n):
    if lang == 'ar':
        return ar_events(n)
    return '%d high-impact release%s' % (n, '' if n == 1 else 's')


def ar_num(n, one, two, few, many):
    """Arabic agrees with the number: 1 حدث, 2 حدثان, 4 أحداث, 20 حدثًا."""
    if n == 1:
        return one
    if n == 2:
        return two
    if 3 <= n <= 10:
        return few
    return many


def week_parts(model):
    now = cal_dt(model['fetched_at'])
    high = [e for e in model['events'] if e['imp'] == 'high']
    up = sorted([e for e in high if cal_dt(e['utc']) > now], key=lambda e: e['utc'])
    mins = collections.Counter(e['utc'] for e in up)
    cluster = max(mins.values()) if mins else 0
    past = sorted([e for e in high if e['released'] and e['actual']],
                  key=lambda e: e['utc'], reverse=True)
    return now, high, up, cluster, past


def week_cards(high, past):
    future = sorted([e for e in high if not e['released']], key=lambda e: e['utc'])
    return (past + future)[:3]


def week_verdict(T, lang, n_up, cluster):
    if n_up == 0:
        return T['verdict_none']
    if cluster >= 2:
        return T['verdict_cluster'] % (week_count(lang, n_up), cluster)
    return T['verdict_plain'] % week_count(lang, n_up)


def week_stat_up(T, lang, n):
    return T['stat_up'] % week_count(lang, n)


def week_table(T, up, lang='en'):
    if not up:
        return '<p class="muted">%s</p>' % esc(T['none'])
    out = ['<table class="wk"><thead><tr>']
    for i, h in enumerate(T['th']):
        cls = ' class="num"' if i >= 3 else ''
        out.append('<th%s>%s</th>' % (cls, esc(h)))
    out.append('<th></th></tr></thead><tbody>')
    for e in up[:4]:
        d = cal_dt(e['utc'])
        src = e.get('source') or ''
        out.append(
            '<tr><td class="t"><time data-utc="%s">%s</time><small>%s</small></td>'
            % (e['utc'], d.strftime('%H:%M'), d.strftime('%a %d %b')) +
            '<td class="c"><span class="cur">%s</span></td>' % esc(e['cur']) +
            '<td class="n">%s</td>' % cal_name_html(lang, e, cal_by_id().get(e.get('id') or '')) +
            '<td class="num">%s</td>' % ('<bdi dir="ltr">%s</bdi>' % esc(e['forecast']) if e['forecast'] else '—') +
            '<td class="num">%s</td>' % ('<bdi dir="ltr">%s</bdi>' % esc(e['previous']) if e['previous'] else '—') +
            '<td class="s">%s</td>' % (
                '<a class="src" href="%s" target="_blank" rel="noopener noreferrer"><bdi dir="ltr">%s</bdi></a>'
                % (esc(src), esc(cal_agency(src))) if src else '') +
            '</tr>')
    out.append('</tbody></table>')
    return ''.join(out)


def week_card(T, e, lang='en'):
    released = e['released'] and e['actual']
    value = e['actual'] if released else e['forecast']
    bits = [esc(T['released'] if released else T['due'])]
    if released and e['forecast']:
        bits.append(esc(T['fc']) + ' <bdi dir="ltr">%s</bdi>' % esc(e['forecast']))
    if e['previous']:
        bits.append(esc(T['prev']) + ' <bdi dir="ltr">%s</bdi>' % esc(e['previous']))
    src = e.get('source') or ''
    return (
        '<div class="num-card">'
        '<div class="k"><bdi dir="ltr">%s</bdi> · %s</div>'
        '<div class="v"><bdi dir="ltr">%s</bdi></div>'
        '<div class="d">%s</div>'
        '%s</div>') % (
        esc(e['cur']), cal_name_html(lang, e, cal_by_id().get(e.get('id') or '')),
        esc(value) if value else '—',
        ' · '.join(bits),
        '<div class="h"><a href="%s" target="_blank" rel="noopener noreferrer"><bdi dir="ltr">%s</bdi></a></div>'
        % (esc(src), esc(cal_agency(src))) if src else '')


def build_week_page(lang, depth):
    model = load_calendar()
    if not model or not model.get('events'):
        return None
    T = WEEK_T[lang]
    now, high, up, cluster, past = week_parts(model)
    cards = week_cards(high, past)
    if not cards:
        return None

    stats = [week_stat_up(T, lang, len(up))]
    if cluster >= 2:
        stats.append(T['stat_cluster'] % cluster)
    stats.append(T['stat_stale'] % cal_stamp(model, lang))
    stats_html = ''.join('<li>%s</li>' % esc(s) for s in stats)

    nxt = up[0] if up else None
    strip = ''
    if nxt:
        d = cal_dt(nxt['utc'])
        strip = (
            '<div class="nextup week-strip"><div><div class="who">%s</div>'
            '<div class="when"><time data-utc="%s">%s</time> · %s</div></div>'
            '<div class="what">%s</div>'
            '<div class="cd" data-count="%s" data-long></div></div>') % (
            esc(T['next_k']), nxt['utc'], d.strftime('%H:%M'), esc(nxt['cur']),
            cal_name_html(lang, nxt, cal_by_id().get(nxt.get('id') or '')), nxt['utc'])

    stale = ('<p class="stale-note" id="stalewarn" data-fetched="%s" hidden>%s</p>'
             % (model['fetched_at'], esc(T['stale'] % cal_stamp(model, lang))))

    mech = ''.join('<p>%s</p>' % esc(p) for p in T['mech'])
    notes = ''.join('<p>%s</p>' % p for p in T['note'])

    body = (
        '<section class="page-head"><div class="wrap">'
        '<p class="crumbs"><a href="%s">%s</a><span aria-hidden="true">/</span><span>%s</span></p>'
        '<p class="eyebrow">%s</p><h1>%s</h1><p class="lede">%s</p>'
        '<ul class="stats">%s</ul></div></section>'
        '<div class="wrap">%s'
        '<div class="verdict"><h2>%s</h2><p>%s</p></div>'
        '<h2 class="week-h">%s</h2>'
        '<div class="three">%s</div>'
        '<p class="muted week-note">%s</p>'
        '<div class="prose-note"><h2 class="week-h">%s</h2>%s</div>'
        '<h2 class="week-h week-still">%s</h2><p class="muted week-note">%s</p>'
        '%s%s'
        '<div class="foot-note">%s</div>'
        '</div>') % (
        href(lang, '', depth), esc(T['crumb'][0]), esc(T['crumb'][1]),
        esc(T['eyebrow']), esc(T['h1']), esc(T['lede']), stats_html, stale,
        esc(week_verdict(T, lang, len(up), cluster)), esc(T['verdict_note']),
        esc(T['numbers']), ''.join(week_card(T, e, lang) for e in cards), esc(T['numbers_note']),
        esc(T['mech_h']), mech,
        esc(T['still']), T['tz'], week_table(T, up, lang), strip, notes)

    title = '%s — %s' % (T['h1'], 'Samir Arman' if lang == 'en' else 'سمير أرمان')
    path = prefix(lang) + 'week/index.html'
    out = head(lang, depth, title, T['lede'], page_class='page-week', sheet='catalogue', path=path)
    out += header(lang, depth, current='', page='week/index.html')
    out += body
    out += '</main>'
    out += footer(lang, depth)
    js = (WEEK_JS.replace('%%COUNT%%', COUNT_JS)
          .replace('%%STALE_MS%%', str(WEEK_STALE_MS))
          .replace('%%LOCALE%%', 'en-GB' if lang == 'en' else 'ar-u-nu-latn'))
    out += '<script>%s</script>\n</body>\n</html>\n' % js
    return out


def _git_lastmod():
    """The date each page's HTML last changed in the repository, newest first.
    The sitemap is written before the commit that contains the build, so each
    date is that page's previous change, which is what lastmod should mean. A
    page that has never been committed has no date and gets no lastmod."""
    try:
        out = subprocess.run(['git', '-C', ROOT, 'log', '--format=@%cI', '--name-only', '--', 'docs'],
                             capture_output=True, text=True, timeout=120).stdout
    except Exception:
        return {}
    found, cur = {}, None
    for line in out.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith('@'):
            cur = line[1:]
        elif cur and line.startswith('docs/'):
            found.setdefault(line, cur)
    return found


def build_404():
    """One page for every address that does not exist, in both languages. GitHub
    Pages serves this file at whatever missing path was asked for, so every link
    and every stylesheet goes through a <base> tag pointing at the site root: a
    relative link would otherwise resolve against the address the visitor typed."""
    en = {'h': 'This page does not exist',
          'p': 'The address you followed is not on this site. Every expert advisor is in the catalogue, with the filters and the search.',
          'c': 'The catalogue', 'home': 'The home page'}
    ar = {'h': 'هذه الصفحة غير موجودة',
          'p': 'العنوان الذي فتحته غير موجود على هذا الموقع. كل المستشارات في الكتالوج، مع الفلاتر والبحث.',
          'c': 'الكتالوج', 'home': 'الصفحة الرئيسية'}
    return (head('en', 0, en['h'] + ' — ' + SITE['brand']['name'], en['p'], 'page-legal', 'design',
                 path='404.html', ld='<meta name="robots" content="noindex">', base=SITE_URL + '/')
            + header('en', 0, page='404.html')  # header() opens <main id="main">
            + '<div class="wrap">'
            + '<div class="article-head"><h1 class="h1">' + esc(en['h']) + '</h1>'
            + '<p class="standfirst">' + esc(en['p']) + '</p></div>'
            + '<section class="section" style="padding-top:0"><div class="legal">'
            + '<p><a href="ea/">' + esc(en['c']) + '</a> &middot; <a href="./">' + esc(en['home']) + '</a></p>'
            + '<div lang="ar" dir="rtl" style="margin-top:34px">'
            + '<h2>' + esc(ar['h']) + '</h2>'
            + '<p>' + esc(ar['p']) + '</p>'
            + '<p><a href="ar/ea/">' + esc(ar['c']) + '</a> &middot; <a href="ar/">' + esc(ar['home']) + '</a></p>'
            + '</div></div></section></div></main>'
            + tpl.footer('en', 0, {}))


def build_sitemap():

    cal = load_calendar()
    try:
        news_ok = bool(json.load(open(os.path.join(ROOT, 'data/news.json'),
                                      encoding='utf-8')).get('items'))
    except (FileNotFoundError, ValueError):
        news_ok = False
    # The recommendations page is not listed: it is a promise with nothing
    # behind it yet, so it is out of the sitemap until the section opens.
    pages = ['', 'ea/', 'strategies/', 'request/', 'work/', 'how/', 'questions/',
             'work/new-ea/', 'work/fix/', 'work/conversion/'] + \
            (['calendar/', 'week/'] if cal and cal.get('events') else []) + \
            (['news/'] if news_ok else []) + \
            (['calendar/%s/' % e['slug'] for e in cal_curated()] if cal and cal.get('events') else []) + \
            ['%s/' % d for d in LEGAL_DOCS] + \
            ['strategies/%s/' % st['slug'] for st in STRATS] + \
            ['ea/%s/' % e['slug'] for e in EAS if ea_available('en', e) and ea_available('ar', e)]
    lastmod = _git_lastmod()
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for pg in pages:
        for lang, alt in (('en', 'ar'), ('ar', 'en')):
            loc = '%s/%s%s' % (SITE_URL, prefix(lang), pg)
            other = '%s/%s%s' % (SITE_URL, prefix(alt), pg)
            changed = lastmod.get('docs/%s%sindex.html' % (prefix(lang), pg))
            mod = '<lastmod>%s</lastmod>' % changed[:10] if changed else ''
            out.append('  <url><loc>%s</loc>%s'
                       '<xhtml:link rel="alternate" hreflang="%s" href="%s"/>'
                       '<xhtml:link rel="alternate" hreflang="%s" href="%s"/></url>'
                       % (loc, mod, lang, loc, alt, other))
    out.append('</urlset>')
    return '\n'.join(out) + '\n'


# ---------------------------------------------------------------- main
WORK_PAGES = {
    'new-ea': {
        'title': {'en': 'A new expert advisor, indicator or script',
                  'ar': 'مستشار أو مؤشر أو سكربت جديد'},
        'eyebrow': {'en': 'The work', 'ar': 'العمل'},
        'lede': {
            'en': 'Written in MQL4 or MQL5 from your specification, and delivered as full source that stays yours. An EA that trades, an indicator that plots, or a script that does one thing on the chart.',
            'ar': 'مكتوب بـ MQL4 أو MQL5 من مواصفاتك، ويُسلَّم كودًا كاملًا يبقى لك. مستشار يتداول، أو مؤشر يرسم، أو سكربت يفعل شيئًا واحدًا على الرسم.'},
        'what_h': {'en': 'What the work is', 'ar': 'ما هو العمل'},
        'what': {
            'en': 'The file is written for you, not adapted from something I sell. You describe what it should do; I write it in MQL4 or MQL5 and hand you the source. The source is yours, so the file is yours to keep and to change later.',
            'ar': 'الملف يُكتب لك، ولا يُقتبس من شيء أبيعه. تصف ما يجب أن يفعله، وأكتبه بـ MQL4 أو MQL5 وأسلّمك الكود المصدري. والكود لك، فتحتفظ بالملف وتغيّره لاحقًا كما تريد.'},
        'need_h': {'en': 'What I need from you to start', 'ar': 'ما أحتاجه منك للبدء'},
        'need': [
            {'en': 'The specification: what it should do, in your own words. One sentence is enough to start.',
             'ar': 'المواصفات: ما يجب أن يفعله، بكلماتك. جملة واحدة تكفي للبدء.'},
            {'en': 'The platform: MT4 or MT5.', 'ar': 'المنصة: MT4 أو MT5.'},
            {'en': 'The symbol or symbols, and the timeframe it should run on.',
             'ar': 'الرمز أو الرموز، والإطار الزمني الذي سيعمل عليه.'},
            {'en': 'When you would like it.', 'ar': 'الموعد الذي تريده.'},
        ],
        'get_h': {'en': 'What you receive', 'ar': 'ما تستلمه'},
        'get': [
            {'en': 'The source file and the compiled file.', 'ar': 'الملف المصدري والملف المُجمَّع.'},
            {'en': 'A short note of what changed.', 'ar': 'ملاحظة قصيرة بما تغيّر.'},
            {'en': 'New features and unrelated problems are quoted separately.',
             'ar': 'الميزات الجديدة والمشاكل غير المتصلة تُسعَّر منفصلة.'},
        ],
        'time_h': {'en': 'How long it takes', 'ar': 'كم يستغرق'},
        'time': {
            'en': 'I answer within one working day with the scope, the price and the delivery date, and nothing starts before you agree to both. The date is set for each job once I have read the specification: this site does not promise a fixed number of days for a build.',
            'ar': 'أجيب خلال يوم عمل واحد بالنطاق والسعر وموعد التسليم، ولا شيء يبدأ قبل أن توافق على الاثنين. والموعد يُحدَّد لكل عمل حين أقرأ المواصفات: وهذا الموقع لا يعد بعدد أيام ثابت للبناء.'},
        'not_h': {'en': 'What I will not do', 'ar': 'ما لن أفعله'},
        'not': [
            {'en': 'Promise that it will make money. I write the code; what the market does afterwards is not mine to promise.',
             'ar': 'أن أعدك بأنه سيربح. أنا أكتب الكود، وما يفعله السوق بعدها ليس شيئًا أعد به.'},
            {'en': 'Start before you have agreed to the price and the date.',
             'ar': 'أن أبدأ قبل أن توافق على السعر والموعد.'},
            {'en': 'Add features after the quote without telling you the new price first.',
             'ar': 'أن أضيف ميزات بعد الاتفاق دون أن أخبرك بالسعر الجديد أولًا.'},
        ],
        'ex_h': {'en': 'What a job of this kind looks like', 'ar': 'كيف يبدو عمل من هذا النوع'},
        'ex_note': {
            'en': 'Three shapes of work, written to show the scope. They are not case studies: no client work is published on this site.',
            'ar': 'ثلاث صور للعمل، مكتوبة لبيان النطاق. وليست حالات عملاء: لا يُنشر على هذا الموقع أي عمل لعميل.'},
        'ex': [
            {'t': {'en': 'A session-breakout EA', 'ar': 'مستشار اختراق جلسة'},
             'b': {'en': 'Trades the break of a session range once a day, with a stop and a target in points, and closes whatever is still open when the session ends.',
                   'ar': 'يتداول اختراق نطاق الجلسة مرة واحدة في اليوم، بوقف وهدف بالنقاط، ويغلق ما بقي مفتوحًا في نهاية الجلسة.'}},
            {'t': {'en': 'An indicator on a higher timeframe', 'ar': 'مؤشر على إطار أعلى'},
             'b': {'en': 'Reads one timeframe and plots its signal on the chart you are looking at, so the two can be seen together.',
                   'ar': 'يقرأ إطارًا زمنيًا ويعرض إشارته على الرسم الذي تنظر إليه، لترى الاثنين معًا.'}},
            {'t': {'en': 'A script that closes everything', 'ar': 'سكربت يغلق كل شيء'},
             'b': {'en': 'One command that closes every open position on the account at a set time, for the days you cannot watch the screen.',
                   'ar': 'أمر واحد يغلق كل صفقة مفتوحة على الحساب في وقت محدد، للأيام التي لا تستطيع متابعة الشاشة فيها.'}},
        ],
    },
    'fix': {
        'title': {'en': 'A change, a fix or an addition to an existing file',
                  'ar': 'تعديل أو إصلاح أو إضافة على ملف موجود'},
        'eyebrow': {'en': 'The work', 'ar': 'العمل'},
        'lede': {
            'en': 'Something in your file does not work, or you want a break-even, a trailing stop, a time filter, lot size rules or an extra entry condition. I work on your source file.',
            'ar': 'شيء في ملفك لا يعمل، أو تريد إضافة نقطة التعادل أو التريلينغ ستوب أو فلتر وقت أو قواعد لحجم اللوت أو شرط دخول إضافي. أعمل على ملفك المصدري.'},
        'what_h': {'en': 'What the work is', 'ar': 'ما هو العمل'},
        'what': {
            'en': 'I work on the file you own: I open the .mq4 or the .mq5, find where the behaviour comes from, and change that place. The file stays yours, and the change is written inside your own code.',
            'ar': 'أعمل على الملف الذي تملكه: أفتح ملف mq4 أو mq5، وأجد من أين يأتي السلوك، وأغيّر ذلك الموضع. والملف يبقى لك، والتعديل يُكتب داخل كودك نفسه.'},
        'need_h': {'en': 'What I need from you to start', 'ar': 'ما أحتاجه منك للبدء'},
        'need': [
            {'en': 'The source file: the .mq4 or .mq5, not a compiled EX4 or EX5. A compiled file cannot be edited.',
             'ar': 'الملف المصدري: mq4 أو mq5، لا ملف مُجمَّع بصيغة EX4 أو EX5. فالملف المُجمَّع لا يمكن تعديله.'},
            {'en': 'What it does now.', 'ar': 'ما يفعله الآن.'},
            {'en': 'What it should do instead.', 'ar': 'وما يجب أن يفعله بدلًا من ذلك.'},
            {'en': 'One sentence each is enough.', 'ar': 'جملة واحدة لكل منهما تكفي.'},
        ],
        'get_h': {'en': 'What you receive', 'ar': 'ما تستلمه'},
        'get': [
            {'en': 'The source file and the compiled file.', 'ar': 'الملف المصدري والملف المُجمَّع.'},
            {'en': 'A short note of what changed.', 'ar': 'ملاحظة قصيرة بما تغيّر.'},
            {'en': 'If I cannot fix the fault we agreed on, you pay nothing for that job: it is not delivered and it is not charged.',
             'ar': 'وإن لم أستطع إصلاح العطل الذي اتفقنا عليه، فلا تدفع شيئًا عن ذلك العمل: لم يُسلَّم ولم يُحتسب.'},
        ],
        'time_h': {'en': 'How long it takes', 'ar': 'كم يستغرق'},
        'time': {
            'en': 'I answer within one working day with the scope, the price and the delivery date, and nothing starts before you agree to both. The date is set for each job once I have read the file: this site does not promise a fixed number of days for a change.',
            'ar': 'أجيب خلال يوم عمل واحد بالنطاق والسعر وموعد التسليم، ولا شيء يبدأ قبل أن توافق على الاثنين. والموعد يُحدَّد لكل عمل حين أقرأ الملف: وهذا الموقع لا يعد بعدد أيام ثابت للتعديل.'},
        'not_h': {'en': 'What I will not do', 'ar': 'ما لن أفعله'},
        'not': [
            {'en': 'Work from a compiled EX4 or EX5 on its own. The source is what I edit.',
             'ar': 'أن أعمل على ملف مُجمَّع بصيغة EX4 أو EX5 وحده. الكود المصدري هو ما أعدّله.'},
            {'en': 'Charge for a fault I could not fix.', 'ar': 'أن أتقاضى عن عطل لم أستطع إصلاحه.'},
            {'en': 'Treat a new feature as part of the fix without quoting it separately.',
             'ar': 'أن أعدّ ميزة جديدة جزءًا من الإصلاح دون تسعيرها منفصلة.'},
        ],
        'ex_h': {'en': 'What a job of this kind looks like', 'ar': 'كيف يبدو عمل من هذا النوع'},
        'ex_note': {
            'en': 'Three shapes of work, written to show the scope. They are not case studies: no client work is published on this site.',
            'ar': 'ثلاث صور للعمل، مكتوبة لبيان النطاق. وليست حالات عملاء: لا يُنشر على هذا الموقع أي عمل لعميل.'},
        'ex': [
            {'t': {'en': 'Two positions where there should be one', 'ar': 'صفقتان حيث يجب أن تكون واحدة'},
             'b': {'en': 'The entry condition is checked before the order is sent and not again at the moment it goes, so a spread that widens at the open lets a second one through.',
                   'ar': 'شرط الدخول يُفحص قبل إرسال الأمر ولا يُفحص مرة أخرى لحظة إرساله، فيمرّ أمر ثانٍ حين يتسع السبريد عند الافتتاح.'}},
            {'t': {'en': 'A break-even that never moves the stop', 'ar': 'نقطة تعادل لا تحرّك الوقف'},
             'b': {'en': 'It measures points against the current price instead of against the entry, so the condition is never true.',
                   'ar': 'تقيس النقاط على السعر الحالي بدل قياسها على سعر الدخول، فلا يتحقق الشرط أبدًا.'}},
            {'t': {'en': 'Positions held over the weekend', 'ar': 'صفقات تبقى فوق عطلة الأسبوع'},
             'b': {'en': 'A time filter that closes them on Friday evening, instead of a stop that the gap on Sunday opens straight through.',
                   'ar': 'فلتر وقت يغلقها مساء الجمعة، بدل وقف تفتحه فجوة الأحد مباشرة.'}},
        ],
    },
    'conversion': {
        'title': {'en': 'MQL4 to MQL5, or MQL5 to MQL4', 'ar': 'تحويل بين MQL4 و MQL5'},
        'eyebrow': {'en': 'The work', 'ar': 'العمل'},
        'lede': {
            'en': 'A conversion in either direction, from your source file: full source in, full source out.',
            'ar': 'تحويل في أي اتجاه، من ملفك المصدري: الكود كاملًا دخولًا وخروجًا.'},
        'what_h': {'en': 'What the work is', 'ar': 'ما هو العمل'},
        'what': {
            'en': 'MT4 and MT5 do not use the same calls. Orders are handled differently, indicators are read differently, and some functions have no equivalent at all. A conversion is going through the file and replacing those parts so it runs on the other platform, inside your own source.',
            'ar': 'لا تستخدم MT4 وMT5 الأوامر نفسها. فالأوامر تُدار بطرق مختلفة، والمؤشرات تُقرأ بطرق مختلفة، وبعض الدوال لا مقابل لها أصلًا. والتحويل هو المرور على الملف واستبدال هذه المواضع ليعمل على المنصة الأخرى، داخل كودك أنت.'},
        'need_h': {'en': 'What I need from you to start', 'ar': 'ما أحتاجه منك للبدء'},
        'need': [
            {'en': 'The source file, for the platform it runs on now: the .mq4 or .mq5, not a compiled EX4 or EX5. A conversion is written inside the code, so a compiled file cannot be converted on its own.',
             'ar': 'الملف المصدري، للمنصة التي يعمل عليها الآن: mq4 أو mq5، لا ملف مُجمَّع بصيغة EX4 أو EX5. فالتحويل يُكتب داخل الكود، والملف المُجمَّع لا يمكن تحويله وحده.'},
            {'en': 'The direction: MQL4 to MQL5, or MQL5 to MQL4.',
             'ar': 'الاتجاه: من MQL4 إلى MQL5، أو من MQL5 إلى MQL4.'},
            {'en': 'What the file does, so the converted version can be checked against it.',
             'ar': 'وما يفعله الملف، لتُراجَع النسخة المحوَّلة عليه.'},
        ],
        'get_h': {'en': 'What you receive', 'ar': 'ما تستلمه'},
        'get': [
            {'en': 'The source file and the compiled file, for the platform you are moving to.',
             'ar': 'الملف المصدري والملف المُجمَّع، للمنصة التي تنتقل إليها.'},
            {'en': 'A short note of what changed.', 'ar': 'ملاحظة قصيرة بما تغيّر.'},
            {'en': 'New features and unrelated problems are quoted separately.',
             'ar': 'الميزات الجديدة والمشاكل غير المتصلة تُسعَّر منفصلة.'},
        ],
        'time_h': {'en': 'How long it takes', 'ar': 'كم يستغرق'},
        'time': {
            'en': 'I answer within one working day with the scope, the price and the delivery date, and nothing starts before you agree to both. The date is set for each job once I have read the file: this site does not promise a fixed number of days for a conversion.',
            'ar': 'أجيب خلال يوم عمل واحد بالنطاق والسعر وموعد التسليم، ولا شيء يبدأ قبل أن توافق على الاثنين. والموعد يُحدَّد لكل عمل حين أقرأ الملف: وهذا الموقع لا يعد بعدد أيام ثابت للتحويل.'},
        'not_h': {'en': 'What I will not do', 'ar': 'ما لن أفعله'},
        'not': [
            {'en': 'Convert from a compiled file. Source in, source out.',
             'ar': 'أن أحوّل من ملف مُجمَّع. الكود كاملًا دخولًا وخروجًا.'},
            {'en': 'Promise that the result in the market stays the same.',
             'ar': 'أن أعد بأن نتيجة السوق ستبقى كما هي.'},
            {'en': 'Fold new features into the conversion without quoting them separately.',
             'ar': 'أن أضمّ ميزات جديدة إلى التحويل دون تسعيرها منفصلة.'},
        ],
        'ex_h': {'en': 'What a job of this kind looks like', 'ar': 'كيف يبدو عمل من هذا النوع'},
        'ex_note': {
            'en': 'Three shapes of work, written to show the scope. They are not case studies: no client work is published on this site.',
            'ar': 'ثلاث صور للعمل، مكتوبة لبيان النطاق. وليست حالات عملاء: لا يُنشر على هذا الموقع أي عمل لعميل.'},
        'ex': [
            {'t': {'en': 'An MT4 grid EA', 'ar': 'مستشار شبكة على MT4'},
             'b': {'en': 'It sends and selects orders directly; on MT5 the same job is done through positions, and that is the part the conversion rewrites.',
                   'ar': 'يرسل الأوامر ويختارها مباشرة؛ وعلى MT5 يُؤدّى العمل نفسه عبر الصفقات، وهذا هو الجزء الذي يعيد التحويل كتابته.'}},
            {'t': {'en': 'An indicator that reads another indicator', 'ar': 'مؤشر يقرأ مؤشرًا آخر'},
             'b': {'en': 'On MT4 it reads the other one through iCustom; on MT5 the same reading goes through an indicator handle.',
                   'ar': 'على MT4 يقرأ الآخر عبر iCustom؛ وعلى MT5 يمرّ القراءة نفسها عبر مقبض مؤشر.'}},
            {'t': {'en': 'A script that reads symbol settings', 'ar': 'سكربت يقرأ إعدادات الرمز'},
             'b': {'en': 'On MT4 it asks MarketInfo for the digits, the spread and the lot step; on MT5 those answers come from the symbol functions that replaced it.',
                   'ar': 'على MT4 يسأل MarketInfo عن الخانات والسبريد وخطوة اللوت؛ وعلى MT5 تأتي هذه الإجابات من دوال الرمز التي حلّت مكانها.'}},
        ],
    },
}

WORK_PRICE_NOTE = {
    'h': {'en': 'The price', 'ar': 'السعر'},
    'body': {
        'en': 'The price is quoted after I have read what you send: it depends on what the file has to do. There is no price on this page, and nothing is charged before you agree to it.',
        'ar': 'السعر يُعطى بعد أن أقرأ ما ترسله: فهو يعتمد على ما يجب أن يفعله الملف. ولا سعر على هذه الصفحة، ولا يُحتسب شيء قبل أن توافق عليه.'},
}

WORK_PRIVACY = {
    'en': 'Your work stays private: it is never shared or resold, and a week after delivery, if there is no follow-up, everything is deleted.',
    'ar': 'عملك يبقى خاصًا: لا يُشارك ولا يُباع، وبعد أسبوع من التسليم، إن لم تكن هناك متابعة، يُحذف كل شيء.',
}

WORK_CTA = {'en': 'Send what you have', 'ar': 'أرسل ما لديك'}

# Which draft block on /request/ each kind of work belongs to. The button at the
# foot of a work page opens that page at its own block, so the buyer does not
# pick the kind of work a second time.
WORK_ANCHOR = {'new-ea': 'new', 'fix': 'change', 'conversion': 'convert'}


def build_work_page(lang, depth, key):
    """One page per kind of work. Nothing here is priced: the price comes in the
    reply, after the file has been read."""
    _wire_tpl()
    lab = nav_labels(lang)
    p = WORK_PAGES[key]
    title = t(p['title'], lang)
    path = prefix(lang) + 'work/%s/index.html' % key
    lis = lambda rows: '<ul class="work-list">' + ''.join(
        '<li>%s</li>' % esc(t(r, lang)) for r in rows) + '</ul>'
    ex = ''.join('<div class="work-ex"><h3>%s</h3><p>%s</p></div>'
                 % (esc(t(e['t'], lang)), esc(t(e['b'], lang))) for e in p['ex'])
    body = ('<h2 class="h2">%s</h2><p>%s</p>' % (esc(t(p['what_h'], lang)), esc(t(p['what'], lang)))
            + '<h2 class="h2">%s</h2>%s' % (esc(t(p['need_h'], lang)), lis(p['need']))
            + '<h2 class="h2">%s</h2>%s' % (esc(t(p['get_h'], lang)), lis(p['get']))
            + '<h2 class="h2">%s</h2><p>%s</p>' % (esc(t(p['time_h'], lang)), esc(t(p['time'], lang)))
            + '<h2 class="h2">%s</h2>%s' % (esc(t(p['not_h'], lang)), lis(p['not']))
            + '<h2 class="h2">%s</h2><p class="section-note">%s</p>%s'
              % (esc(t(p['ex_h'], lang)), esc(t(p['ex_note'], lang)), ex)
            + '<h2 class="h2">%s</h2><p>%s</p>' % (esc(t(WORK_PRICE_NOTE['h'], lang)),
                                                    esc(t(WORK_PRICE_NOTE['body'], lang)))
            + '<p class="section-note">%s</p>' % esc(t(WORK_PRIVACY, lang))
            + '<p class="work-cta"><a class="btn" href="%s">%s</a></p>'
              % (href(lang, 'request/', depth) + '#' + WORK_ANCHOR[key], esc(t(WORK_CTA, lang))))
    return (head(lang, depth, title + ' — ' + SITE['brand']['name'], t(p['lede'], lang), 'page-work',
                 path=path,
                 ld=ld_crumb([(SITE['brand']['name'], page_url(prefix(lang))),
                              (t(p['eyebrow'], lang), None), (title, None)]))
            + tpl.header(lang, depth, '', 'work/%s/index.html' % key, lab)
            + '<main>' + SPRITE + '<div class="wrap"><div class="work-col">'
            + tpl.article_head(lang, depth,
                               [(t(p['eyebrow'], lang), None), (title, None)],
                               title, t(p['lede'], lang), '').replace('<div class="meta-row"></div>', '')
            + '<section class="section"><div class="work-body">' + body + '</div></section>'
            + '</div></div></main>'
            + tpl.footer(lang, depth, lab))


# ---------------------------------------------------------------- main
WORK_PAGES = {
    'new-ea': {
        'title': {'en': 'A new expert advisor, indicator or script',
                  'ar': 'مستشار أو مؤشر أو سكربت جديد'},
        'eyebrow': {'en': 'The work', 'ar': 'العمل'},
        'lede': {
            'en': 'Written in MQL4 or MQL5 from your specification, and delivered as full source that stays yours. An EA that trades, an indicator that plots, or a script that does one thing on the chart.',
            'ar': 'مكتوب بـ MQL4 أو MQL5 من مواصفاتك، ويُسلَّم كودًا كاملًا يبقى لك. مستشار يتداول، أو مؤشر يرسم، أو سكربت يفعل شيئًا واحدًا على الرسم.'},
        'what_h': {'en': 'What the work is', 'ar': 'ما هو العمل'},
        'what': {
            'en': 'The file is written for you, not adapted from something I sell. You describe what it should do; I write it in MQL4 or MQL5 and hand you the source. The source is yours, so the file is yours to keep and to change later.',
            'ar': 'الملف يُكتب لك، ولا يُقتبس من شيء أبيعه. تصف ما يجب أن يفعله، وأكتبه بـ MQL4 أو MQL5 وأسلّمك الكود المصدري. والكود لك، فتحتفظ بالملف وتغيّره لاحقًا كما تريد.'},
        'need_h': {'en': 'What I need from you to start', 'ar': 'ما أحتاجه منك للبدء'},
        'need': [
            {'en': 'The specification: what it should do, in your own words. One sentence is enough to start.',
             'ar': 'المواصفات: ما يجب أن يفعله، بكلماتك. جملة واحدة تكفي للبدء.'},
            {'en': 'The platform: MT4 or MT5.', 'ar': 'المنصة: MT4 أو MT5.'},
            {'en': 'The symbol or symbols, and the timeframe it should run on.',
             'ar': 'الرمز أو الرموز، والإطار الزمني الذي سيعمل عليه.'},
            {'en': 'When you would like it.', 'ar': 'الموعد الذي تريده.'},
        ],
        'get_h': {'en': 'What you receive', 'ar': 'ما تستلمه'},
        'get': [
            {'en': 'The source file and the compiled file.', 'ar': 'الملف المصدري والملف المُجمَّع.'},
            {'en': 'A short note of what changed.', 'ar': 'ملاحظة قصيرة بما تغيّر.'},
            {'en': 'New features and unrelated problems are quoted separately.',
             'ar': 'الميزات الجديدة والمشاكل غير المتصلة تُسعَّر منفصلة.'},
        ],
        'time_h': {'en': 'How long it takes', 'ar': 'كم يستغرق'},
        'time': {
            'en': 'I answer within one working day with the scope, the price and the delivery date, and nothing starts before you agree to both. The date is set for each job once I have read the specification: this site does not promise a fixed number of days for a build.',
            'ar': 'أجيب خلال يوم عمل واحد بالنطاق والسعر وموعد التسليم، ولا شيء يبدأ قبل أن توافق على الاثنين. والموعد يُحدَّد لكل عمل حين أقرأ المواصفات: وهذا الموقع لا يعد بعدد أيام ثابت للبناء.'},
        'not_h': {'en': 'What I will not do', 'ar': 'ما لن أفعله'},
        'not': [
            {'en': 'Promise that it will make money. I write the code; what the market does afterwards is not mine to promise.',
             'ar': 'أن أعدك بأنه سيربح. أنا أكتب الكود، وما يفعله السوق بعدها ليس شيئًا أعد به.'},
            {'en': 'Start before you have agreed to the price and the date.',
             'ar': 'أن أبدأ قبل أن توافق على السعر والموعد.'},
            {'en': 'Add features after the quote without telling you the new price first.',
             'ar': 'أن أضيف ميزات بعد الاتفاق دون أن أخبرك بالسعر الجديد أولًا.'},
        ],
        'ex_h': {'en': 'What a job of this kind looks like', 'ar': 'كيف يبدو عمل من هذا النوع'},
        'ex_note': {
            'en': 'Three shapes of work, written to show the scope. They are not case studies: no client work is published on this site.',
            'ar': 'ثلاث صور للعمل، مكتوبة لبيان النطاق. وليست حالات عملاء: لا يُنشر على هذا الموقع أي عمل لعميل.'},
        'ex': [
            {'t': {'en': 'A session-breakout EA', 'ar': 'مستشار اختراق جلسة'},
             'b': {'en': 'Trades the break of a session range once a day, with a stop and a target in points, and closes whatever is still open when the session ends.',
                   'ar': 'يتداول اختراق نطاق الجلسة مرة واحدة في اليوم، بوقف وهدف بالنقاط، ويغلق ما بقي مفتوحًا في نهاية الجلسة.'}},
            {'t': {'en': 'An indicator on a higher timeframe', 'ar': 'مؤشر على إطار أعلى'},
             'b': {'en': 'Reads one timeframe and plots its signal on the chart you are looking at, so the two can be seen together.',
                   'ar': 'يقرأ إطارًا زمنيًا ويعرض إشارته على الرسم الذي تنظر إليه، لترى الاثنين معًا.'}},
            {'t': {'en': 'A script that closes everything', 'ar': 'سكربت يغلق كل شيء'},
             'b': {'en': 'One command that closes every open position on the account at a set time, for the days you cannot watch the screen.',
                   'ar': 'أمر واحد يغلق كل صفقة مفتوحة على الحساب في وقت محدد، للأيام التي لا تستطيع متابعة الشاشة فيها.'}},
        ],
    },
    'fix': {
        'title': {'en': 'A change, a fix or an addition to an existing file',
                  'ar': 'تعديل أو إصلاح أو إضافة على ملف موجود'},
        'eyebrow': {'en': 'The work', 'ar': 'العمل'},
        'lede': {
            'en': 'Something in your file does not work, or you want a break-even, a trailing stop, a time filter, lot size rules or an extra entry condition. I work on your source file.',
            'ar': 'شيء في ملفك لا يعمل، أو تريد إضافة نقطة التعادل أو التريلينغ ستوب أو فلتر وقت أو قواعد لحجم اللوت أو شرط دخول إضافي. أعمل على ملفك المصدري.'},
        'what_h': {'en': 'What the work is', 'ar': 'ما هو العمل'},
        'what': {
            'en': 'I work on the file you own: I open the .mq4 or the .mq5, find where the behaviour comes from, and change that place. The file stays yours, and the change is written inside your own code.',
            'ar': 'أعمل على الملف الذي تملكه: أفتح ملف mq4 أو mq5، وأجد من أين يأتي السلوك، وأغيّر ذلك الموضع. والملف يبقى لك، والتعديل يُكتب داخل كودك نفسه.'},
        'need_h': {'en': 'What I need from you to start', 'ar': 'ما أحتاجه منك للبدء'},
        'need': [
            {'en': 'The source file: the .mq4 or .mq5, not a compiled EX4 or EX5. A compiled file cannot be edited.',
             'ar': 'الملف المصدري: mq4 أو mq5، لا ملف مُجمَّع بصيغة EX4 أو EX5. فالملف المُجمَّع لا يمكن تعديله.'},
            {'en': 'What it does now.', 'ar': 'ما يفعله الآن.'},
            {'en': 'What it should do instead.', 'ar': 'وما يجب أن يفعله بدلًا من ذلك.'},
            {'en': 'One sentence each is enough.', 'ar': 'جملة واحدة لكل منهما تكفي.'},
        ],
        'get_h': {'en': 'What you receive', 'ar': 'ما تستلمه'},
        'get': [
            {'en': 'The source file and the compiled file.', 'ar': 'الملف المصدري والملف المُجمَّع.'},
            {'en': 'A short note of what changed.', 'ar': 'ملاحظة قصيرة بما تغيّر.'},
            {'en': 'If I cannot fix the fault we agreed on, you pay nothing for that job: it is not delivered and it is not charged.',
             'ar': 'وإن لم أستطع إصلاح العطل الذي اتفقنا عليه، فلا تدفع شيئًا عن ذلك العمل: لم يُسلَّم ولم يُحتسب.'},
        ],
        'time_h': {'en': 'How long it takes', 'ar': 'كم يستغرق'},
        'time': {
            'en': 'I answer within one working day with the scope, the price and the delivery date, and nothing starts before you agree to both. The date is set for each job once I have read the file: this site does not promise a fixed number of days for a change.',
            'ar': 'أجيب خلال يوم عمل واحد بالنطاق والسعر وموعد التسليم، ولا شيء يبدأ قبل أن توافق على الاثنين. والموعد يُحدَّد لكل عمل حين أقرأ الملف: وهذا الموقع لا يعد بعدد أيام ثابت للتعديل.'},
        'not_h': {'en': 'What I will not do', 'ar': 'ما لن أفعله'},
        'not': [
            {'en': 'Work from a compiled EX4 or EX5 on its own. The source is what I edit.',
             'ar': 'أن أعمل على ملف مُجمَّع بصيغة EX4 أو EX5 وحده. الكود المصدري هو ما أعدّله.'},
            {'en': 'Charge for a fault I could not fix.', 'ar': 'أن أتقاضى عن عطل لم أستطع إصلاحه.'},
            {'en': 'Treat a new feature as part of the fix without quoting it separately.',
             'ar': 'أن أعدّ ميزة جديدة جزءًا من الإصلاح دون تسعيرها منفصلة.'},
        ],
        'ex_h': {'en': 'What a job of this kind looks like', 'ar': 'كيف يبدو عمل من هذا النوع'},
        'ex_note': {
            'en': 'Three shapes of work, written to show the scope. They are not case studies: no client work is published on this site.',
            'ar': 'ثلاث صور للعمل، مكتوبة لبيان النطاق. وليست حالات عملاء: لا يُنشر على هذا الموقع أي عمل لعميل.'},
        'ex': [
            {'t': {'en': 'Two positions where there should be one', 'ar': 'صفقتان حيث يجب أن تكون واحدة'},
             'b': {'en': 'The entry condition is checked before the order is sent and not again at the moment it goes, so a spread that widens at the open lets a second one through.',
                   'ar': 'شرط الدخول يُفحص قبل إرسال الأمر ولا يُفحص مرة أخرى لحظة إرساله، فيمرّ أمر ثانٍ حين يتسع السبريد عند الافتتاح.'}},
            {'t': {'en': 'A break-even that never moves the stop', 'ar': 'نقطة تعادل لا تحرّك الوقف'},
             'b': {'en': 'It measures points against the current price instead of against the entry, so the condition is never true.',
                   'ar': 'تقيس النقاط على السعر الحالي بدل قياسها على سعر الدخول، فلا يتحقق الشرط أبدًا.'}},
            {'t': {'en': 'Positions held over the weekend', 'ar': 'صفقات تبقى فوق عطلة الأسبوع'},
             'b': {'en': 'A time filter that closes them on Friday evening, instead of a stop that the gap on Sunday opens straight through.',
                   'ar': 'فلتر وقت يغلقها مساء الجمعة، بدل وقف تفتحه فجوة الأحد مباشرة.'}},
        ],
    },
    'conversion': {
        'title': {'en': 'MQL4 to MQL5, or MQL5 to MQL4', 'ar': 'تحويل بين MQL4 و MQL5'},
        'eyebrow': {'en': 'The work', 'ar': 'العمل'},
        'lede': {
            'en': 'A conversion in either direction, from your source file: full source in, full source out.',
            'ar': 'تحويل في أي اتجاه، من ملفك المصدري: الكود كاملًا دخولًا وخروجًا.'},
        'what_h': {'en': 'What the work is', 'ar': 'ما هو العمل'},
        'what': {
            'en': 'MT4 and MT5 do not use the same calls. Orders are handled differently, indicators are read differently, and some functions have no equivalent at all. A conversion is going through the file and replacing those parts so it runs on the other platform, inside your own source.',
            'ar': 'لا تستخدم MT4 وMT5 الأوامر نفسها. فالأوامر تُدار بطرق مختلفة، والمؤشرات تُقرأ بطرق مختلفة، وبعض الدوال لا مقابل لها أصلًا. والتحويل هو المرور على الملف واستبدال هذه المواضع ليعمل على المنصة الأخرى، داخل كودك أنت.'},
        'need_h': {'en': 'What I need from you to start', 'ar': 'ما أحتاجه منك للبدء'},
        'need': [
            {'en': 'The source file, for the platform it runs on now: the .mq4 or .mq5, not a compiled EX4 or EX5. A conversion is written inside the code, so a compiled file cannot be converted on its own.',
             'ar': 'الملف المصدري، للمنصة التي يعمل عليها الآن: mq4 أو mq5، لا ملف مُجمَّع بصيغة EX4 أو EX5. فالتحويل يُكتب داخل الكود، والملف المُجمَّع لا يمكن تحويله وحده.'},
            {'en': 'The direction: MQL4 to MQL5, or MQL5 to MQL4.',
             'ar': 'الاتجاه: من MQL4 إلى MQL5، أو من MQL5 إلى MQL4.'},
            {'en': 'What the file does, so the converted version can be checked against it.',
             'ar': 'وما يفعله الملف، لتُراجَع النسخة المحوَّلة عليه.'},
        ],
        'get_h': {'en': 'What you receive', 'ar': 'ما تستلمه'},
        'get': [
            {'en': 'The source file and the compiled file, for the platform you are moving to.',
             'ar': 'الملف المصدري والملف المُجمَّع، للمنصة التي تنتقل إليها.'},
            {'en': 'A short note of what changed.', 'ar': 'ملاحظة قصيرة بما تغيّر.'},
            {'en': 'New features and unrelated problems are quoted separately.',
             'ar': 'الميزات الجديدة والمشاكل غير المتصلة تُسعَّر منفصلة.'},
        ],
        'time_h': {'en': 'How long it takes', 'ar': 'كم يستغرق'},
        'time': {
            'en': 'I answer within one working day with the scope, the price and the delivery date, and nothing starts before you agree to both. The date is set for each job once I have read the file: this site does not promise a fixed number of days for a conversion.',
            'ar': 'أجيب خلال يوم عمل واحد بالنطاق والسعر وموعد التسليم، ولا شيء يبدأ قبل أن توافق على الاثنين. والموعد يُحدَّد لكل عمل حين أقرأ الملف: وهذا الموقع لا يعد بعدد أيام ثابت للتحويل.'},
        'not_h': {'en': 'What I will not do', 'ar': 'ما لن أفعله'},
        'not': [
            {'en': 'Convert from a compiled file. Source in, source out.',
             'ar': 'أن أحوّل من ملف مُجمَّع. الكود كاملًا دخولًا وخروجًا.'},
            {'en': 'Promise that the result in the market stays the same.',
             'ar': 'أن أعد بأن نتيجة السوق ستبقى كما هي.'},
            {'en': 'Fold new features into the conversion without quoting them separately.',
             'ar': 'أن أضمّ ميزات جديدة إلى التحويل دون تسعيرها منفصلة.'},
        ],
        'ex_h': {'en': 'What a job of this kind looks like', 'ar': 'كيف يبدو عمل من هذا النوع'},
        'ex_note': {
            'en': 'Three shapes of work, written to show the scope. They are not case studies: no client work is published on this site.',
            'ar': 'ثلاث صور للعمل، مكتوبة لبيان النطاق. وليست حالات عملاء: لا يُنشر على هذا الموقع أي عمل لعميل.'},
        'ex': [
            {'t': {'en': 'An MT4 grid EA', 'ar': 'مستشار شبكة على MT4'},
             'b': {'en': 'It sends and selects orders directly; on MT5 the same job is done through positions, and that is the part the conversion rewrites.',
                   'ar': 'يرسل الأوامر ويختارها مباشرة؛ وعلى MT5 يُؤدّى العمل نفسه عبر الصفقات، وهذا هو الجزء الذي يعيد التحويل كتابته.'}},
            {'t': {'en': 'An indicator that reads another indicator', 'ar': 'مؤشر يقرأ مؤشرًا آخر'},
             'b': {'en': 'On MT4 it reads the other one through iCustom; on MT5 the same reading goes through an indicator handle.',
                   'ar': 'على MT4 يقرأ الآخر عبر iCustom؛ وعلى MT5 يمرّ القراءة نفسها عبر مقبض مؤشر.'}},
            {'t': {'en': 'A script that reads symbol settings', 'ar': 'سكربت يقرأ إعدادات الرمز'},
             'b': {'en': 'On MT4 it asks MarketInfo for the digits, the spread and the lot step; on MT5 those answers come from the symbol functions that replaced it.',
                   'ar': 'على MT4 يسأل MarketInfo عن الخانات والسبريد وخطوة اللوت؛ وعلى MT5 تأتي هذه الإجابات من دوال الرمز التي حلّت مكانها.'}},
        ],
    },
}

WORK_PRICE_NOTE = {
    'h': {'en': 'The price', 'ar': 'السعر'},
    'body': {
        'en': 'The price is quoted after I have read what you send: it depends on what the file has to do. There is no price on this page, and nothing is charged before you agree to it.',
        'ar': 'السعر يُعطى بعد أن أقرأ ما ترسله: فهو يعتمد على ما يجب أن يفعله الملف. ولا سعر على هذه الصفحة، ولا يُحتسب شيء قبل أن توافق عليه.'},
}

WORK_PRIVACY = {
    'en': 'Your work stays private: it is never shared or resold, and a week after delivery, if there is no follow-up, everything is deleted.',
    'ar': 'عملك يبقى خاصًا: لا يُشارك ولا يُباع، وبعد أسبوع من التسليم، إن لم تكن هناك متابعة، يُحذف كل شيء.',
}

WORK_CTA = {'en': 'Send what you have', 'ar': 'أرسل ما لديك'}

# Which draft block on /request/ each kind of work belongs to. The button at the
# foot of a work page opens that page at its own block, so the buyer does not
# pick the kind of work a second time.
WORK_ANCHOR = {'new-ea': 'new', 'fix': 'change', 'conversion': 'convert'}


# ---------------------------------------------------------------- main
# ---------------------------------------------------------------- recommendations
RECO_CACHE = {}


def load_reco():
    """The daily reading as the generator wrote it. A missing or unreadable file
    leaves the section on its opening note rather than printing a page with
    holes in it."""
    if 'd' in RECO_CACHE:
        return RECO_CACHE['d']
    d = {}
    try:
        with open(os.path.join(ROOT, 'data/reco.json'), encoding='utf-8') as f:
            cand = json.load(f)
        if cand.get('strength') and cand.get('call'):
            d = cand
    except Exception:
        d = {}
    RECO_CACHE['d'] = d
    return d


def _ltr(x, lang):
    """A Latin run: pair codes, prices and figures get their own direction so
    they read the same inside an Arabic sentence."""
    return '<bdi dir="ltr">%s</bdi>' % x if lang == 'ar' else str(x)


def _pct(v, lang):
    return _ltr(('%+.2f%%' % v), lang)


def _pxn(v, pair=''):
    """A price as digits, with the number of decimals its pair is quoted in.
    A yen pair carries three, everything else five; showing 154.22000 for USDJPY
    reads like a mistake on a page whose whole point is that the numbers are
    exact. Plain text, for places that cannot carry markup: an alt attribute."""
    return ('%.3f' if (pair or '').upper().endswith('JPY') else '%.5f') % v


def _px(v, lang, pair=''):
    """The same number, isolated left-to-right for an Arabic line."""
    return _ltr(_pxn(v, pair), lang)


MONTHS = {
    'en': ['January', 'February', 'March', 'April', 'May', 'June', 'July',
           'August', 'September', 'October', 'November', 'December'],
    'ar': ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو',
           'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر'],
}


def _day(iso, lang):
    """A date the way a reader says it: 31 December 2026."""
    try:
        d = dt.date.fromisoformat(str(iso)[:10])
    except Exception:
        return str(iso)
    return '%d %s %d' % (d.day, MONTHS[lang][d.month - 1], d.year)


def _taken(d, lang):
    """When the reading was taken: the day written out, Cairo time with GMT
    beside it, and the day the data runs to. A bare machine stamp like
    2027-01-02 04:43:20 tells a reader nothing about which clock it is on."""
    cairo = (d.get('generated_at') or '').replace('T', ' ')
    utc = (d.get('generated_at_utc') or '').replace('T', ' ').rstrip('Z')
    through = d.get('data_through') or ''
    if not cairo:
        return _day(through, lang) if through else ''
    day = _day(cairo[:10], lang)
    clock = _ltr(cairo[11:16], lang)
    gmt = ''
    if utc:
        # One run, so the hour and its zone cannot drift apart in an Arabic line.
        gmt = (' (<bdi dir="ltr">' + utc[11:16] + ' GMT</bdi>)') if lang == 'ar' \
              else (' (' + utc[11:16] + ' GMT)')
    if lang == 'en':
        out = day + ', ' + clock + ' Cairo' + gmt
        if through:
            out += ', on data through ' + _day(through, lang)
        return out
    out = day + '، الساعة ' + clock + ' بتوقيت القاهرة' + gmt
    if through:
        out += '، على بيانات حتى ' + _day(through, lang)
    return out


def _next_line(d, lang):
    """When the next call lands. This is the line that gives a reader a reason
    to come back, so it says the day and the hour, and it says plainly that a
    shut market produces no call."""
    cairo = (d.get('next_call_cairo') or '').replace('T', ' ')
    if not cairo:
        return ''
    day = _day(cairo[:10], lang)
    clock = _ltr(cairo[11:16], lang)
    if lang == 'en':
        return ('Next call: ' + day + ', about ' + clock
                + ' Cairo, right after the New York close. No call on Saturday, '
                  'Sunday or a market holiday.')
    return ('التوصية التالية: ' + day + '، نحو ' + clock
            + ' بتوقيت القاهرة، بعد إغلاق نيويورك مباشرة. ولا توصية السبت والأحد '
              'أو في عطلة السوق.')


def _day_short(iso, lang):
    """The same date in three words or fewer, for a table on a phone: 14 Dec 2026."""
    try:
        dd = dt.date.fromisoformat(str(iso)[:10])
    except Exception:
        return str(iso)
    return '%d %s %d' % (dd.day, CAL_MONTHS_SHORT[lang][dd.month - 1], dd.year)


def build_recommendations(lang, depth):
    """The recommendations page: the risk warning first, exactly as it stands,
    then the five blocks in his order - strength, the call, the record, the
    method, the data note. Every figure comes from data/reco.json."""
    _wire_tpl()
    d = load_reco()
    if not d:
        return build_reco_placeholder(lang, depth)

    lab = nav_labels(lang)
    page = 'recommendations/index.html'
    title = {'en': 'Recommendations', 'ar': 'التوصيات'}[lang]
    lede = {
        'en': 'One call a session, from a rule written out in full below, with every call that follows it listed underneath: the wins, the losses, and the ones that never filled.',
        'ar': 'توصية واحدة في كل جلسة، بقاعدة مكتوبة كاملة أدناه، وكل توصية تليها مسجّلة تحتها: الرابحة والخاسرة والتي لم تُنفَّذ.',
    }[lang]
    warn_h = {'en': 'Before anything else', 'ar': 'قبل أي شيء'}[lang]
    warn = {'en': 'This is general market commentary, not investment advice. '
                  'Trading forex, gold and crypto carries a real risk of losing money, '
                  'and past results do not indicate what comes next. Nothing here is a '
                  'promise or a guarantee of any result. Do not trade money you cannot '
                  'afford to lose. If you act on anything I publish, that decision is '
                  'yours and I am not liable for it.',
            'ar': 'هذا تعليق عام على السوق وليس نصيحة استثمارية. التداول في العملات '
                  'والذهب والعملات المشفرة يعرّضك لخسارة حقيقية لمالك، والنتائج السابقة '
                  'لا تدل على ما سيأتي. ولا شيء هنا وعد أو ضمان لأي نتيجة. لا تتداول '
                  'بمال لا تستطيع خسارته. وإذا تصرفت بناءً على أي شيء أنشره فالقرار '
                  'قرارك، وأنا غير مسؤول عنه.'}[lang]
    warn_link = {'en': 'The full risk page', 'ar': 'صفحة المخاطر كاملة'}[lang]
    arrow = {'en': '→', 'ar': '←'}[lang]

    call = d['call']
    rec = d.get('record') or {}
    hist = d.get('history') or []
    gen = (d.get('generated_at') or '').replace('T', ' ')
    through = d.get('data_through') or ''

    def blk(eyebrow, h2, note=''):
        return ('<div class="head"><p class="eyebrow">' + esc(eyebrow) + '</p>'
                '<h2 class="h2">' + h2 + '</h2>'
                + ('<div class="head-row"><p class="lede">' + note + '</p></div>' if note else '')
                + '</div>')

    # ---------------------------------------------------------- 1. strength
    rows = []
    for i, s in enumerate(d['strength'], 1):
        rows.append('<tr><td class="rank">%s</td><td class="cur">%s</td><td class="num">%s</td></tr>'
                    % (i, _ltr(s['code'], lang), _pct(s['pct'], lang)))
    strength = (
        blk({'en': 'Latest reading', 'ar': 'آخر قراءة'}[lang],
             {'en': 'Currency strength', 'ar': 'قوة العملات'}[lang],
             {'en': 'The eight majors, strongest to weakest. The number is the average change of '
                    'each currency against the other seven over the last five days, in percent: '
                    'positive is a gain on average, negative a loss.',
              'ar': 'العملات الثماني الرئيسية من الأقوى إلى الأضعف. والرقم هو متوسط تغيّر كل عملة '
                    'مقابل السبع الأخرى خلال خمسة أيام، بالنسبة المئوية: الموجب ربح في المتوسط، '
                    'والسالب خسارة.'}[lang])
        + '<div class="table-wrap"><table class="reco-table strength">'
        + '<thead><tr><th scope="col">' + {'en': 'Rank', 'ar': 'الترتيب'}[lang] + '</th>'
        + '<th scope="col">' + {'en': 'Currency', 'ar': 'العملة'}[lang] + '</th>'
        + '<th scope="col" class="num">' + {'en': 'Change over five days', 'ar': 'التغيّر في خمسة أيام'}[lang] + '</th>'
        + '</tr></thead><tbody>' + ''.join(rows) + '</tbody></table></div>'
        + '<p class="reco-note">' + {
            'en': 'Reading taken ' + _taken(d, lang) + '.',
            'ar': 'القراءة مأخوذة في ' + _taken(d, lang) + '.',
        }[lang] + '</p>'
        + ('<p class="reco-note reco-next">' + _next_line(d, lang) + '</p>'
           if _next_line(d, lang) else ''))

    # ---------------------------------------------------------- 2. the call
    side_word = {'SELL': {'en': 'Sell', 'ar': 'بيع'}, 'BUY': {'en': 'Buy', 'ar': 'شراء'}}[call['side']][lang]
    h2_call = (side_word + ' ' + _ltr(call['pair'], lang))
    sentence = ({
        'en': 'Sell if price falls to ' + _px(call['entry'], lang, call.get('pair')) + '.',
        'ar': 'بِع إذا هبط السعر إلى ' + _px(call['entry'], lang, call.get('pair')) + '.',
    } if call['side'] == 'SELL' else {
        'en': 'Buy if price rises to ' + _px(call['entry'], lang, call.get('pair')) + '.',
        'ar': 'اشترِ إذا صعد السعر إلى ' + _px(call['entry'], lang, call.get('pair')) + '.',
    })[lang]
    pending_note = {
        'en': 'That is a pending order at the daily pivot, not a price you get now. Nothing is open '
              'until price reaches the level, and the call is finished at the stop or at the close '
              'of the next session.',
        'ar': 'هذا أمر معلّق عند مستوى البيفوت اليومي، وليس سعرًا تحصل عليه الآن. لا شيء مفتوح حتى '
              'يصل السعر إلى المستوى، وتنتهي التوصية عند الوقف أو عند إغلاق الجلسة التالية.',
    }[lang]
    lv = call['levels']
    facts = [
        ({'en': 'Pair', 'ar': 'الزوج'}[lang], _ltr(call['pair'], lang)),
        ({'en': 'Side', 'ar': 'الاتجاه'}[lang], side_word),
        ({'en': 'Entry', 'ar': 'الدخول'}[lang], _px(call['entry'], lang, call.get('pair')) + ' <span class="muted">(P, ' + {'en': 'pending', 'ar': 'معلّق'}[lang] + ')</span>'),
        ({'en': 'Stop', 'ar': 'الوقف'}[lang], _px(call['stop'], lang, call.get('pair')) + ' <span class="muted">(R1)</span>'),
        ({'en': 'Target', 'ar': 'الهدف'}[lang], _px(call['target'], lang, call.get('pair')) + ' <span class="muted">(' + call.get('target_name', '') + ')</span>'),
        ({'en': 'Reward to risk', 'ar': 'العائد إلى المخاطرة'}[lang], _ltr('%.2f' % call['rr'], lang)),
    ]
    facts_html = ''.join('<div class="reco-fact"><dt>%s</dt><dd>%s</dd></div>' % (esc(k), v) for k, v in facts)
    roles = {'P': {'en': 'Entry', 'ar': 'الدخول'}, 'R1': {'en': 'Stop', 'ar': 'الوقف'},
             call.get('target_name', 'S2'): {'en': 'Target', 'ar': 'الهدف'}}
    pivot_rows = []
    for name in ('R3', 'R2', 'R1', 'P', 'S1', 'S2', 'S3'):
        if name not in lv:
            continue
        role = roles.get(name)
        cls = ' class="is-' + ('entry' if name == 'P' else ('stop' if name == 'R1' else 'target')) + '"' if role else ''
        pivot_rows.append('<tr%s><td class="lvl">%s</td><td class="num">%s</td><td>%s</td></tr>'
                          % (cls, _ltr(name, lang), _px(lv[name], lang, call.get('pair')),
                             esc(role[lang]) if role else '<span class="muted">—</span>'))
    caption = {
        'en': call['pair'] + ' daily candles to ' + _day(through, lang)
              + ', with the entry, the stop and the target drawn on the chart.',
        'ar': 'شموع ' + call['pair'] + ' اليومية حتى ' + _day(through, lang)
              + '، وعليها الدخول والوقف والهدف.',
    }[lang]
    # One chart for both languages, labelled in Latin, and the Arabic page
    # carries its Arabic in the caption under it. Arabic drawn inside the figure
    # lost its joins and ran the wrong way over the prices, so the labels stay
    # Latin and the two chart files are the same drawing.
    chart = 'call-%s' % ('ar' if lang == 'ar' else 'en')
    chart_alt = {
        'en': call['pair'] + ' daily candles to ' + _day(through, lang)
              + ', with the entry at ' + _pxn(call['entry'], call.get('pair'))
              + ', the stop at ' + _pxn(call['stop'], call.get('pair')) + ' and the target at '
              + _pxn(call['target'], call.get('pair')) + ' drawn on the chart.',
        'ar': 'شموع ' + call['pair'] + ' اليومية حتى ' + _day(through, lang)
              + '، وعليها الدخول عند ' + _pxn(call['entry'], call.get('pair'))
              + ' والوقف عند ' + _pxn(call['stop'], call.get('pair')) + ' والهدف عند '
              + _pxn(call['target'], call.get('pair')) + '.',
    }[lang]
    call_block = (
        blk({'en': 'The call', 'ar': 'التوصية'}[lang], h2_call, '')
        + '<p class="reco-note reco-horizon">' + {
            'en': 'Short term: one session.',
            'ar': 'قصيرة الأجل: جلسة واحدة.'}[lang] + '</p>'
        + '<figure class="reco-figure"><img src="' + asset('assets/img/reco/' + chart + '-1200.webp', depth) + '" '
        + 'srcset="' + asset('assets/img/reco/' + chart + '-800.webp', depth) + ' 800w, '
        + asset('assets/img/reco/' + chart + '-1200.webp', depth) + ' 1200w" '
        + 'sizes="(max-width: 760px) 92vw, 900px" width="1200" height="672" loading="lazy" decoding="async" '
        + 'alt="' + esc(chart_alt) + '">'
        + '<figcaption>' + esc(caption) + '</figcaption></figure>'
        + '<p class="reco-call-line">' + sentence + '</p>'
        + '<p class="reco-call-note">' + esc(pending_note) + '</p>'
        + '<dl class="reco-facts">' + facts_html + '</dl>'
        + '<div class="table-wrap"><table class="reco-table pivots">'
        + '<thead><tr><th scope="col">' + {'en': 'Level', 'ar': 'المستوى'}[lang] + '</th>'
        + '<th scope="col" class="num">' + {'en': 'Price', 'ar': 'السعر'}[lang] + '</th>'
        + '<th scope="col">' + {'en': 'In this call', 'ar': 'في هذه التوصية'}[lang] + '</th></tr></thead>'
        + '<tbody>' + ''.join(pivot_rows) + '</tbody></table></div>')

    # ---------------------------------------------------------- 3. the record
    played = rec.get('played', 0)
    wins = rec.get('wins', 0)
    losses = rec.get('losses', 0)
    void = rec.get('void', 0)
    wr = rec.get('win_rate')
    total_r = rec.get('total_r', 0.0)
    stats = [
        ({'en': 'Played', 'ar': 'نُفِّذت'}[lang], _ltr(played, lang)),
        ({'en': 'Won', 'ar': 'رابحة'}[lang], _ltr(wins, lang)),
        ({'en': 'Lost', 'ar': 'خاسرة'}[lang], _ltr(losses, lang)),
        ({'en': 'Void', 'ar': 'ملغاة'}[lang], _ltr(void, lang)),
        ({'en': 'Win rate', 'ar': 'نسبة النجاح'}[lang], _ltr('%.0f%%' % (wr * 100), lang) if wr is not None else '<span class="muted">—</span>'),
        ({'en': 'Net', 'ar': 'الصافي'}[lang], _ltr(('%+.2f' % total_r) + 'R', lang)),
    ]
    stats_html = ''.join('<li><span class="n">%s</span>%s</li>' % (v, esc(k)) for k, v in stats)
    hrows = []
    for h in hist:
        res = h.get('result', '')
        res_txt = {'open': {'en': 'Open', 'ar': 'مفتوحة'},
                   'win': {'en': 'Win', 'ar': 'رابحة'},
                   'loss': {'en': 'Loss', 'ar': 'خاسرة'},
                   'void': {'en': 'Void', 'ar': 'ملغاة'}}.get(res, {}).get(lang, res)
        r_val = h.get('r')
        # How it ended: target, stop, the session close, or never filled. The
        # daily job records this when it settles a call, so the row says what
        # happened rather than only whether it won.
        end_txt = {'target': {'en': 'Target', 'ar': 'الهدف'},
                   'stop': {'en': 'Stop', 'ar': 'الوقف'},
                   'closed at the session close': {'en': 'Session close', 'ar': 'عند الإغلاق'},
                   'price never reached the entry': {'en': 'Never filled', 'ar': 'لم تُنفَّذ'}}.get(
                       h.get('settled') or '', {}).get(lang)
        hrows.append('<tr><td class="c-date"><span class="dl">%s</span><span class="ds">%s</span></td><td class="c-pair">%s</td><td class="c-side">%s</td>'
                     '<td class="num c-entry">%s</td><td class="num c-stop">%s</td>'
                     '<td class="num c-target">%s</td><td class="c-result">%s</td>'
                     '<td class="c-ended">%s</td><td class="num c-r">%s</td></tr>'
                     % (_day(h.get('date', ''), lang), _day_short(h.get('date', ''), lang), _ltr(h.get('pair', ''), lang),
                        esc({'SELL': {'en': 'Sell', 'ar': 'بيع'}, 'BUY': {'en': 'Buy', 'ar': 'شراء'}}.get(h.get('side'), {}).get(lang, h.get('side', ''))),
                        _px(h['entry'], lang, h.get('pair')) if h.get('entry') is not None else '—',
                        _px(h['stop'], lang, h.get('pair')) if h.get('stop') is not None else '—',
                        _px(h['target'], lang, h.get('pair')) if h.get('target') is not None else '—',
                        esc(res_txt),
                        esc(end_txt) if end_txt else '<span class="muted">—</span>',
                        _ltr('%+.2f' % r_val, lang) if r_val is not None else '<span class="muted">—</span>'))
        # On a phone the three price columns are off, so the levels travel with
        # the row instead of leaving the page: the method block promises the
        # record is published in full, and the entry, the stop and the target
        # are what make an R real and a "never filled" call plausible.
        lv_line = ' · '.join(
            '%s %s' % (esc({'Entry': {'en': 'Entry', 'ar': 'الدخول'}, 'Stop': {'en': 'Stop', 'ar': 'الوقف'},
                            'Target': {'en': 'Target', 'ar': 'الهدف'}}[k][lang]),
                       _px(h[v], lang, h.get('pair')) if h.get(v) is not None else '—')
            for k, v in (('Entry', 'entry'), ('Stop', 'stop'), ('Target', 'target')))
        hrows.append('<tr class="lvrow"><td colspan="9">' + lv_line + '</td></tr>')
    # Which columns a phone keeps. The three prices go, because the call block
    # above already carries them and they are what pushes Result, Ended and R
    # off the screen; a clipped price reads as a broken number, not as a table
    # that scrolls.
    COL_CLASS = {'date': 'c-date', 'pair': 'c-pair', 'side': 'c-side', 'entry': 'num c-entry',
                 'stop': 'num c-stop', 'target': 'num c-target', 'result': 'c-result',
                 'ended': 'c-ended', 'r': 'num c-r'}
    record_block = (
        blk({'en': 'The record', 'ar': 'السجل'}[lang],
             {'en': 'Every call, played or not', 'ar': 'كل توصية، نُفِّذت أو لا'}[lang],
             {'en': 'Wins and losses both stay on this page, and so do the calls where price never '
                    'reached the entry. That is the point of this section.',
              'ar': 'الرابحة والخاسرة تبقى على هذه الصفحة، وكذلك التوصيات التي لم يصل فيها السعر إلى '
                    'الدخول. وهذا هو معنى هذا القسم.'}[lang])
        + '<ul class="reco-stats">' + stats_html + '</ul>'
        + '<p class="reco-note">' + {
            'en': 'A void is a call where price never reached the entry, so nothing was opened and '
                  'nothing was won or lost.',
            'ar': 'الملغاة هي التوصية التي لم يصل فيها السعر إلى الدخول، فلم يُفتح شيء ولم يُربح أو '
                  'يُخسر شيء.'}[lang] + '</p>'
        + '<div class="table-wrap"><table class="reco-table history">'
        + '<thead><tr>' + ''.join('<th scope="col" class="%s">%s</th>' % (COL_CLASS.get(k, 'c-' + k),
                                    ('<span class="hl">%s</span><span class="hs">%s</span>' % (
                                        esc(v), esc({'en': 'Date', 'ar': 'التاريخ'}[lang])))
                                    if k == 'date' else esc(v))
                                  for k, v in [( 'date', {'en': 'Based on', 'ar': 'محسوبة على'}[lang]),
                                               ('pair', {'en': 'Pair', 'ar': 'الزوج'}[lang]),
                                               ('side', {'en': 'Side', 'ar': 'الاتجاه'}[lang]),
                                               ('entry', {'en': 'Entry', 'ar': 'الدخول'}[lang]),
                                               ('stop', {'en': 'Stop', 'ar': 'الوقف'}[lang]),
                                               ('target', {'en': 'Target', 'ar': 'الهدف'}[lang]),
                                               ('result', {'en': 'Result', 'ar': 'النتيجة'}[lang]),
                                               ('ended', {'en': 'Ended', 'ar': 'انتهت'}[lang]),
                                               ('r', 'R')])
        + '</tr></thead><tbody>' + ''.join(hrows) + '</tbody></table></div>'
        # Only while the record is empty, and only when there is something to
        # say: an always-present paragraph would become an empty bordered box
        # the moment the first call settles. The second sentence removes itself
        # as soon as a session trades, because data_through moves.
        + (('<p class="reco-honest">'
            + esc({'en': 'No call has finished yet. The one above is the first, and it is still waiting for its entry.',
                   'ar': 'لم تنتهِ أي توصية بعد. والتوصية أعلاه هي الأولى، وما زالت تنتظر وصول السعر إلى الدخول.'}[lang])
            + ((' ' + esc({'en': 'It was written from the close on %s, and no session has traded since, so there is nothing to settle yet.' % _day(d.get('data_through', ''), lang),
                           'ar': 'كُتبت من إغلاق %s، ولم تُتداول جلسة بعد، فلا شيء يُحسم حتى الآن.' % _day(d.get('data_through', ''), lang)}[lang]))
               if d.get('data_through') and d.get('data_through') == (d.get('call') or {}).get('based_on') else '')
            + '</p>')
           if played == 0 and not any(h.get('result') in ('win', 'loss') for h in hist) else ''))

    # ---------------------------------------------------------- 4. the method
    sell = call['side'] == 'SELL'
    steps = {
        'en': [
            'The eight majors are ranked against each other over the last five days.',
            'The strongest against the weakest gives the pair, and the trade goes with the strong side: '
            'here ' + call['strong'] + ' is the strongest and ' + call['weak'] + ' the weakest, so the '
            'call is a ' + ('sell' if sell else 'buy') + ' on ' + call['pair'] + '.',
            'The entry is the daily pivot level, P.',
            'The stop is the next pivot beyond the entry: ' + ('R1 for a sell' if sell else 'S1 for a buy') + '.',
            'The target is the first pivot that gives at least one and a half times the risk. Here that '
            'is ' + call.get('target_name', '') + ', at ' + ('%.2f' % call['rr']) + ' times the risk.',
            'One call at a time. It is finished at the stop, or at the close of the next session.',
        ],
        'ar': [
            'تُرتَّب العملات الثماني الرئيسية بعضها مقابل بعض خلال خمسة أيام.',
            'الأقوى مقابل الأضعف يعطي الزوج، والتداول يميل مع الجانب القوي: هنا ' + call['strong']
            + ' هو الأقوى و' + call['weak'] + ' الأضعف، فالتوصية ' + ('بيع' if sell else 'شراء')
            + ' على ' + call['pair'] + '.',
            'الدخول هو مستوى البيفوت اليومي، P.',
            'الوقف هو البيفوت التالي بعد الدخول: ' + ('R1 في حالة البيع' if sell else 'S1 في حالة الشراء') + '.',
            'الهدف هو أول بيفوت يعطي مثل ونصف مثل المخاطرة على الأقل. وهنا هو '
            + call.get('target_name', '') + '، عند ' + ('%.2f' % call['rr']) + ' من المخاطرة.',
            'توصية واحدة في كل مرة. وتنتهي عند الوقف، أو عند إغلاق الجلسة التالية.',
        ],
    }[lang]
    method_block = (
        blk({'en': 'The method', 'ar': 'الطريقة'}[lang],
             {'en': 'How the call is made', 'ar': 'كيف تُصنع التوصية'}[lang], '')
        + '<ol class="reco-steps">' + ''.join('<li>' + esc(s) + '</li>' for s in steps) + '</ol>'
        + '<p class="reco-honest">' + esc({
            'en': 'This is a rule applied to price, not a prediction. It is not a guarantee, and the record above is published in full so you can judge it for yourself.',
            'ar': 'هذه قاعدة مطبَّقة على السعر، وليست تنبؤًا. وليست ضمانًا، والسجل أعلاه منشور كاملًا لتحكم بنفسك.'}[lang]) + '</p>')

    # ---------------------------------------------------------- 5. the data
    data_block = (
        blk({'en': 'The data', 'ar': 'البيانات'}[lang],
             {'en': 'Where these numbers come from', 'ar': 'من أين تأتي هذه الأرقام'}[lang], '')
        + '<p class="reco-data">' + {
            'en': 'Prices are daily candles. The reading above was taken ' + _taken(d, lang)
                  + ', and the call is recomputed on fresh data before each session.',
            'ar': 'الأسعار شموع يومية. والقراءة أعلاه مأخوذة في ' + _taken(d, lang)
                  + '، والتوصية تُحسب من جديد على بيانات حديثة قبل كل جلسة.',
        }[lang] + '</p>')

    # The page is still unlisted: out of the nav and out of the sitemap, and told
    # to keep out of the index until he says otherwise.
    return (head(lang, depth, title + ' — ' + SITE['brand']['name'], lede,
                      'page-reco', 'index', path=prefix(lang) + page,
                      ld='<meta name="robots" content="noindex">\n'
                         + ld_crumb([(SITE['brand']['name'], page_url(prefix(lang))), (title, None)]))
            + tpl.header(lang, depth, 'recommendations', page, lab)
            + '<main>' + SPRITE + '<div class="wrap">'
            + '<section class="reco-warn" aria-labelledby="reco-warn-h">'
            + '<h2 id="reco-warn-h">' + esc(warn_h) + '</h2>'
            + '<p>' + esc(warn) + '</p>'
            + '<p class="reco-warn-link"><a href="' + href(lang, 'risk/', depth) + '">'
            + esc(warn_link) + ' ' + arrow + '</a></p></section>'
            + '<div class="article-head"><h1 class="h1">' + esc(title) + '</h1>'
            + '<p class="standfirst">' + esc(lede) + '</p></div>'
            + '<section class="section reco-block" id="strength">' + strength + '</section>'
            + '<section class="section reco-block" id="call">' + call_block + '</section>'
            + '<section class="section reco-block" id="record">' + record_block + '</section>'
            + '<section class="section reco-block" id="method">' + method_block + '</section>'
            + '<section class="section reco-block" id="data">' + data_block + '</section>'
            + '</div></main>'
            + tpl.footer(lang, depth, lab))


def build_reco_placeholder(lang, depth):
    """The recommendations section, not open yet. Two things and nothing else,
    in his order: the risk warning first, then the announcement. No field, no
    countdown, no sample call, no instrument, no date, no frequency, and no
    broker of any kind."""
    _wire_tpl()
    lab = nav_labels(lang)
    title = {'en': 'Recommendations', 'ar': 'التوصيات'}[lang]
    # The standfirst does not open on the heading's own word, and the Arabic is
    # his own sentence: a section does not open itself, its opening does.
    lede = {'en': 'Opening soon. Free, and it stays free.',
            'ar': 'قريبًا افتتاح قسم التوصيات، ويبقى مجانيًا.'}[lang]
    warn_h = {'en': 'Before anything else', 'ar': 'قبل أي شيء'}[lang]
    warn = {'en': 'This is general market commentary, not investment advice. '
                  'Trading forex, gold and crypto carries a real risk of losing money, '
                  'and past results do not indicate what comes next. Nothing here is a '
                  'promise or a guarantee of any result. Do not trade money you cannot '
                  'afford to lose. If you act on anything I publish, that decision is '
                  'yours and I am not liable for it.',
            'ar': 'هذا تعليق عام على السوق وليس نصيحة استثمارية. التداول في العملات '
                  'والذهب والعملات المشفرة يعرّضك لخسارة حقيقية لمالك، والنتائج السابقة '
                  'لا تدل على ما سيأتي. ولا شيء هنا وعد أو ضمان لأي نتيجة. لا تتداول '
                  'بمال لا تستطيع خسارته. وإذا تصرفت بناءً على أي شيء أنشره فالقرار '
                  'قرارك، وأنا غير مسؤول عنه.'}[lang]
    warn_link = {'en': 'The full risk page', 'ar': 'صفحة المخاطر كاملة'}[lang]
    page = 'recommendations/index.html'
    # The page is not advertised: out of the nav, out of the sitemap, and told to
    # keep out of the index until the section opens.
    return (head(lang, depth, title + ' — ' + SITE['brand']['name'], lede,
                 'page-reco', 'index', path=prefix(lang) + page,
                 ld='<meta name="robots" content="noindex">\n'
                    + ld_crumb([(SITE['brand']['name'], page_url(prefix(lang))), (title, None)]))
            + tpl.header(lang, depth, 'recommendations', page, lab)
            + '<main>' + SPRITE + '<div class="wrap">'
            + '<section class="reco-warn" aria-labelledby="reco-warn-h">'
            + '<h2 id="reco-warn-h">' + esc(warn_h) + '</h2>'
            + '<p>' + esc(warn) + '</p>'
            + '<p class="reco-warn-link"><a href="' + href(lang, 'risk/', depth) + '">'
            + esc(warn_link) + ' ' + {'en': '→', 'ar': '←'}[lang] + '</a></p></section>'
            + '<div class="article-head">'
            + '<h1 class="h1">' + esc(title) + '</h1>'
            + '<p class="standfirst">' + esc(lede) + '</p>'
            + '</div>'
            + '</div></main>'
            + tpl.footer(lang, depth, lab))


# ---------------------------------------------------------------- main
WORK_PAGES = {
    'new-ea': {
        'title': {'en': 'A new expert advisor, indicator or script',
                  'ar': 'مستشار أو مؤشر أو سكربت جديد'},
        'eyebrow': {'en': 'The work', 'ar': 'العمل'},
        'lede': {
            'en': 'Written in MQL4 or MQL5 from your specification, and delivered as full source that stays yours. An EA that trades, an indicator that plots, or a script that does one thing on the chart.',
            'ar': 'مكتوب بـ MQL4 أو MQL5 من مواصفاتك، ويُسلَّم كودًا كاملًا يبقى لك. مستشار يتداول، أو مؤشر يرسم، أو سكربت يفعل شيئًا واحدًا على الرسم.'},
        'what_h': {'en': 'What the work is', 'ar': 'ما هو العمل'},
        'what': {
            'en': 'The file is written for you, not adapted from something I sell. You describe what it should do; I write it in MQL4 or MQL5 and hand you the source. The source is yours, so the file is yours to keep and to change later.',
            'ar': 'الملف يُكتب لك، ولا يُقتبس من شيء أبيعه. تصف ما يجب أن يفعله، وأكتبه بـ MQL4 أو MQL5 وأسلّمك الكود المصدري. والكود لك، فتحتفظ بالملف وتغيّره لاحقًا كما تريد.'},
        'need_h': {'en': 'What I need from you to start', 'ar': 'ما أحتاجه منك للبدء'},
        'need': [
            {'en': 'The specification: what it should do, in your own words. One sentence is enough to start.',
             'ar': 'المواصفات: ما يجب أن يفعله، بكلماتك. جملة واحدة تكفي للبدء.'},
            {'en': 'The platform: MT4 or MT5.', 'ar': 'المنصة: MT4 أو MT5.'},
            {'en': 'The symbol or symbols, and the timeframe it should run on.',
             'ar': 'الرمز أو الرموز، والإطار الزمني الذي سيعمل عليه.'},
            {'en': 'When you would like it.', 'ar': 'الموعد الذي تريده.'},
        ],
        'get_h': {'en': 'What you receive', 'ar': 'ما تستلمه'},
        'get': [
            {'en': 'The source file and the compiled file.', 'ar': 'الملف المصدري والملف المُجمَّع.'},
            {'en': 'A short note of what changed.', 'ar': 'ملاحظة قصيرة بما تغيّر.'},
            {'en': 'New features and unrelated problems are quoted separately.',
             'ar': 'الميزات الجديدة والمشاكل غير المتصلة تُسعَّر منفصلة.'},
        ],
        'time_h': {'en': 'How long it takes', 'ar': 'كم يستغرق'},
        'time': {
            'en': 'I answer within one working day with the scope, the price and the delivery date, and nothing starts before you agree to both. The date is set for each job once I have read the specification: this site does not promise a fixed number of days for a build.',
            'ar': 'أجيب خلال يوم عمل واحد بالنطاق والسعر وموعد التسليم، ولا شيء يبدأ قبل أن توافق على الاثنين. والموعد يُحدَّد لكل عمل حين أقرأ المواصفات: وهذا الموقع لا يعد بعدد أيام ثابت للبناء.'},
        'not_h': {'en': 'What I will not do', 'ar': 'ما لن أفعله'},
        'not': [
            {'en': 'Promise that it will make money. I write the code; what the market does afterwards is not mine to promise.',
             'ar': 'أن أعدك بأنه سيربح. أنا أكتب الكود، وما يفعله السوق بعدها ليس شيئًا أعد به.'},
            {'en': 'Start before you have agreed to the price and the date.',
             'ar': 'أن أبدأ قبل أن توافق على السعر والموعد.'},
            {'en': 'Add features after the quote without telling you the new price first.',
             'ar': 'أن أضيف ميزات بعد الاتفاق دون أن أخبرك بالسعر الجديد أولًا.'},
        ],
        'ex_h': {'en': 'What a job of this kind looks like', 'ar': 'كيف يبدو عمل من هذا النوع'},
        'ex_note': {
            'en': 'Three shapes of work, written to show the scope. They are not case studies: no client work is published on this site.',
            'ar': 'ثلاث صور للعمل، مكتوبة لبيان النطاق. وليست حالات عملاء: لا يُنشر على هذا الموقع أي عمل لعميل.'},
        'ex': [
            {'t': {'en': 'A session-breakout EA', 'ar': 'مستشار اختراق جلسة'},
             'b': {'en': 'Trades the break of a session range once a day, with a stop and a target in points, and closes whatever is still open when the session ends.',
                   'ar': 'يتداول اختراق نطاق الجلسة مرة واحدة في اليوم، بوقف وهدف بالنقاط، ويغلق ما بقي مفتوحًا في نهاية الجلسة.'}},
            {'t': {'en': 'An indicator on a higher timeframe', 'ar': 'مؤشر على إطار أعلى'},
             'b': {'en': 'Reads one timeframe and plots its signal on the chart you are looking at, so the two can be seen together.',
                   'ar': 'يقرأ إطارًا زمنيًا ويعرض إشارته على الرسم الذي تنظر إليه، لترى الاثنين معًا.'}},
            {'t': {'en': 'A script that closes everything', 'ar': 'سكربت يغلق كل شيء'},
             'b': {'en': 'One command that closes every open position on the account at a set time, for the days you cannot watch the screen.',
                   'ar': 'أمر واحد يغلق كل صفقة مفتوحة على الحساب في وقت محدد، للأيام التي لا تستطيع متابعة الشاشة فيها.'}},
        ],
    },
    'fix': {
        'title': {'en': 'A change, a fix or an addition to an existing file',
                  'ar': 'تعديل أو إصلاح أو إضافة على ملف موجود'},
        'eyebrow': {'en': 'The work', 'ar': 'العمل'},
        'lede': {
            'en': 'Something in your file does not work, or you want a break-even, a trailing stop, a time filter, lot size rules or an extra entry condition. I work on your source file.',
            'ar': 'شيء في ملفك لا يعمل، أو تريد إضافة نقطة التعادل أو التريلينغ ستوب أو فلتر وقت أو قواعد لحجم اللوت أو شرط دخول إضافي. أعمل على ملفك المصدري.'},
        'what_h': {'en': 'What the work is', 'ar': 'ما هو العمل'},
        'what': {
            'en': 'I work on the file you own: I open the .mq4 or the .mq5, find where the behaviour comes from, and change that place. The file stays yours, and the change is written inside your own code.',
            'ar': 'أعمل على الملف الذي تملكه: أفتح ملف mq4 أو mq5، وأجد من أين يأتي السلوك، وأغيّر ذلك الموضع. والملف يبقى لك، والتعديل يُكتب داخل كودك نفسه.'},
        'need_h': {'en': 'What I need from you to start', 'ar': 'ما أحتاجه منك للبدء'},
        'need': [
            {'en': 'The source file: the .mq4 or .mq5, not a compiled EX4 or EX5. A compiled file cannot be edited.',
             'ar': 'الملف المصدري: mq4 أو mq5، لا ملف مُجمَّع بصيغة EX4 أو EX5. فالملف المُجمَّع لا يمكن تعديله.'},
            {'en': 'What it does now.', 'ar': 'ما يفعله الآن.'},
            {'en': 'What it should do instead.', 'ar': 'وما يجب أن يفعله بدلًا من ذلك.'},
            {'en': 'One sentence each is enough.', 'ar': 'جملة واحدة لكل منهما تكفي.'},
        ],
        'get_h': {'en': 'What you receive', 'ar': 'ما تستلمه'},
        'get': [
            {'en': 'The source file and the compiled file.', 'ar': 'الملف المصدري والملف المُجمَّع.'},
            {'en': 'A short note of what changed.', 'ar': 'ملاحظة قصيرة بما تغيّر.'},
            {'en': 'If I cannot fix the fault we agreed on, you pay nothing for that job: it is not delivered and it is not charged.',
             'ar': 'وإن لم أستطع إصلاح العطل الذي اتفقنا عليه، فلا تدفع شيئًا عن ذلك العمل: لم يُسلَّم ولم يُحتسب.'},
        ],
        'time_h': {'en': 'How long it takes', 'ar': 'كم يستغرق'},
        'time': {
            'en': 'I answer within one working day with the scope, the price and the delivery date, and nothing starts before you agree to both. The date is set for each job once I have read the file: this site does not promise a fixed number of days for a change.',
            'ar': 'أجيب خلال يوم عمل واحد بالنطاق والسعر وموعد التسليم، ولا شيء يبدأ قبل أن توافق على الاثنين. والموعد يُحدَّد لكل عمل حين أقرأ الملف: وهذا الموقع لا يعد بعدد أيام ثابت للتعديل.'},
        'not_h': {'en': 'What I will not do', 'ar': 'ما لن أفعله'},
        'not': [
            {'en': 'Work from a compiled EX4 or EX5 on its own. The source is what I edit.',
             'ar': 'أن أعمل على ملف مُجمَّع بصيغة EX4 أو EX5 وحده. الكود المصدري هو ما أعدّله.'},
            {'en': 'Charge for a fault I could not fix.', 'ar': 'أن أتقاضى عن عطل لم أستطع إصلاحه.'},
            {'en': 'Treat a new feature as part of the fix without quoting it separately.',
             'ar': 'أن أعدّ ميزة جديدة جزءًا من الإصلاح دون تسعيرها منفصلة.'},
        ],
        'ex_h': {'en': 'What a job of this kind looks like', 'ar': 'كيف يبدو عمل من هذا النوع'},
        'ex_note': {
            'en': 'Three shapes of work, written to show the scope. They are not case studies: no client work is published on this site.',
            'ar': 'ثلاث صور للعمل، مكتوبة لبيان النطاق. وليست حالات عملاء: لا يُنشر على هذا الموقع أي عمل لعميل.'},
        'ex': [
            {'t': {'en': 'Two positions where there should be one', 'ar': 'صفقتان حيث يجب أن تكون واحدة'},
             'b': {'en': 'The entry condition is checked before the order is sent and not again at the moment it goes, so a spread that widens at the open lets a second one through.',
                   'ar': 'شرط الدخول يُفحص قبل إرسال الأمر ولا يُفحص مرة أخرى لحظة إرساله، فيمرّ أمر ثانٍ حين يتسع السبريد عند الافتتاح.'}},
            {'t': {'en': 'A break-even that never moves the stop', 'ar': 'نقطة تعادل لا تحرّك الوقف'},
             'b': {'en': 'It measures points against the current price instead of against the entry, so the condition is never true.',
                   'ar': 'تقيس النقاط على السعر الحالي بدل قياسها على سعر الدخول، فلا يتحقق الشرط أبدًا.'}},
            {'t': {'en': 'Positions held over the weekend', 'ar': 'صفقات تبقى فوق عطلة الأسبوع'},
             'b': {'en': 'A time filter that closes them on Friday evening, instead of a stop that the gap on Sunday opens straight through.',
                   'ar': 'فلتر وقت يغلقها مساء الجمعة، بدل وقف تفتحه فجوة الأحد مباشرة.'}},
        ],
    },
    'conversion': {
        'title': {'en': 'MQL4 to MQL5, or MQL5 to MQL4', 'ar': 'تحويل بين MQL4 و MQL5'},
        'eyebrow': {'en': 'The work', 'ar': 'العمل'},
        'lede': {
            'en': 'A conversion in either direction, from your source file: full source in, full source out.',
            'ar': 'تحويل في أي اتجاه، من ملفك المصدري: الكود كاملًا دخولًا وخروجًا.'},
        'what_h': {'en': 'What the work is', 'ar': 'ما هو العمل'},
        'what': {
            'en': 'MT4 and MT5 do not use the same calls. Orders are handled differently, indicators are read differently, and some functions have no equivalent at all. A conversion is going through the file and replacing those parts so it runs on the other platform, inside your own source.',
            'ar': 'لا تستخدم MT4 وMT5 الأوامر نفسها. فالأوامر تُدار بطرق مختلفة، والمؤشرات تُقرأ بطرق مختلفة، وبعض الدوال لا مقابل لها أصلًا. والتحويل هو المرور على الملف واستبدال هذه المواضع ليعمل على المنصة الأخرى، داخل كودك أنت.'},
        'need_h': {'en': 'What I need from you to start', 'ar': 'ما أحتاجه منك للبدء'},
        'need': [
            {'en': 'The source file, for the platform it runs on now: the .mq4 or .mq5, not a compiled EX4 or EX5. A conversion is written inside the code, so a compiled file cannot be converted on its own.',
             'ar': 'الملف المصدري، للمنصة التي يعمل عليها الآن: mq4 أو mq5، لا ملف مُجمَّع بصيغة EX4 أو EX5. فالتحويل يُكتب داخل الكود، والملف المُجمَّع لا يمكن تحويله وحده.'},
            {'en': 'The direction: MQL4 to MQL5, or MQL5 to MQL4.',
             'ar': 'الاتجاه: من MQL4 إلى MQL5، أو من MQL5 إلى MQL4.'},
            {'en': 'What the file does, so the converted version can be checked against it.',
             'ar': 'وما يفعله الملف، لتُراجَع النسخة المحوَّلة عليه.'},
        ],
        'get_h': {'en': 'What you receive', 'ar': 'ما تستلمه'},
        'get': [
            {'en': 'The source file and the compiled file, for the platform you are moving to.',
             'ar': 'الملف المصدري والملف المُجمَّع، للمنصة التي تنتقل إليها.'},
            {'en': 'A short note of what changed.', 'ar': 'ملاحظة قصيرة بما تغيّر.'},
            {'en': 'New features and unrelated problems are quoted separately.',
             'ar': 'الميزات الجديدة والمشاكل غير المتصلة تُسعَّر منفصلة.'},
        ],
        'time_h': {'en': 'How long it takes', 'ar': 'كم يستغرق'},
        'time': {
            'en': 'I answer within one working day with the scope, the price and the delivery date, and nothing starts before you agree to both. The date is set for each job once I have read the file: this site does not promise a fixed number of days for a conversion.',
            'ar': 'أجيب خلال يوم عمل واحد بالنطاق والسعر وموعد التسليم، ولا شيء يبدأ قبل أن توافق على الاثنين. والموعد يُحدَّد لكل عمل حين أقرأ الملف: وهذا الموقع لا يعد بعدد أيام ثابت للتحويل.'},
        'not_h': {'en': 'What I will not do', 'ar': 'ما لن أفعله'},
        'not': [
            {'en': 'Convert from a compiled file. Source in, source out.',
             'ar': 'أن أحوّل من ملف مُجمَّع. الكود كاملًا دخولًا وخروجًا.'},
            {'en': 'Promise that the result in the market stays the same.',
             'ar': 'أن أعد بأن نتيجة السوق ستبقى كما هي.'},
            {'en': 'Fold new features into the conversion without quoting them separately.',
             'ar': 'أن أضمّ ميزات جديدة إلى التحويل دون تسعيرها منفصلة.'},
        ],
        'ex_h': {'en': 'What a job of this kind looks like', 'ar': 'كيف يبدو عمل من هذا النوع'},
        'ex_note': {
            'en': 'Three shapes of work, written to show the scope. They are not case studies: no client work is published on this site.',
            'ar': 'ثلاث صور للعمل، مكتوبة لبيان النطاق. وليست حالات عملاء: لا يُنشر على هذا الموقع أي عمل لعميل.'},
        'ex': [
            {'t': {'en': 'An MT4 grid EA', 'ar': 'مستشار شبكة على MT4'},
             'b': {'en': 'It sends and selects orders directly; on MT5 the same job is done through positions, and that is the part the conversion rewrites.',
                   'ar': 'يرسل الأوامر ويختارها مباشرة؛ وعلى MT5 يُؤدّى العمل نفسه عبر الصفقات، وهذا هو الجزء الذي يعيد التحويل كتابته.'}},
            {'t': {'en': 'An indicator that reads another indicator', 'ar': 'مؤشر يقرأ مؤشرًا آخر'},
             'b': {'en': 'On MT4 it reads the other one through iCustom; on MT5 the same reading goes through an indicator handle.',
                   'ar': 'على MT4 يقرأ الآخر عبر iCustom؛ وعلى MT5 يمرّ القراءة نفسها عبر مقبض مؤشر.'}},
            {'t': {'en': 'A script that reads symbol settings', 'ar': 'سكربت يقرأ إعدادات الرمز'},
             'b': {'en': 'On MT4 it asks MarketInfo for the digits, the spread and the lot step; on MT5 those answers come from the symbol functions that replaced it.',
                   'ar': 'على MT4 يسأل MarketInfo عن الخانات والسبريد وخطوة اللوت؛ وعلى MT5 تأتي هذه الإجابات من دوال الرمز التي حلّت مكانها.'}},
        ],
    },
}

WORK_PRICE_NOTE = {
    'h': {'en': 'The price', 'ar': 'السعر'},
    'body': {
        'en': 'The price is quoted after I have read what you send: it depends on what the file has to do. There is no price on this page, and nothing is charged before you agree to it.',
        'ar': 'السعر يُعطى بعد أن أقرأ ما ترسله: فهو يعتمد على ما يجب أن يفعله الملف. ولا سعر على هذه الصفحة، ولا يُحتسب شيء قبل أن توافق عليه.'},
}

WORK_PRIVACY = {
    'en': 'Your work stays private: it is never shared or resold, and a week after delivery, if there is no follow-up, everything is deleted.',
    'ar': 'عملك يبقى خاصًا: لا يُشارك ولا يُباع، وبعد أسبوع من التسليم، إن لم تكن هناك متابعة، يُحذف كل شيء.',
}

WORK_CTA = {'en': 'Send what you have', 'ar': 'أرسل ما لديك'}

# Which draft block on /request/ each kind of work belongs to. The button at the
# foot of a work page opens that page at its own block, so the buyer does not
# pick the kind of work a second time.
WORK_ANCHOR = {'new-ea': 'new', 'fix': 'change', 'conversion': 'convert'}


def build_work_page(lang, depth, key):
    """One page per kind of work. Nothing here is priced: the price comes in the
    reply, after the file has been read."""
    _wire_tpl()
    lab = nav_labels(lang)
    p = WORK_PAGES[key]
    title = t(p['title'], lang)
    path = prefix(lang) + 'work/%s/index.html' % key
    lis = lambda rows: '<ul class="work-list">' + ''.join(
        '<li>%s</li>' % esc(t(r, lang)) for r in rows) + '</ul>'
    ex = ''.join('<div class="work-ex"><h3>%s</h3><p>%s</p></div>'
                 % (esc(t(e['t'], lang)), esc(t(e['b'], lang))) for e in p['ex'])
    body = ('<h2 class="h2">%s</h2><p>%s</p>' % (esc(t(p['what_h'], lang)), esc(t(p['what'], lang)))
            + '<h2 class="h2">%s</h2>%s' % (esc(t(p['need_h'], lang)), lis(p['need']))
            + '<h2 class="h2">%s</h2>%s' % (esc(t(p['get_h'], lang)), lis(p['get']))
            + '<h2 class="h2">%s</h2><p>%s</p>' % (esc(t(p['time_h'], lang)), esc(t(p['time'], lang)))
            + '<h2 class="h2">%s</h2>%s' % (esc(t(p['not_h'], lang)), lis(p['not']))
            + '<h2 class="h2">%s</h2><p class="section-note">%s</p>%s'
              % (esc(t(p['ex_h'], lang)), esc(t(p['ex_note'], lang)), ex)
            + '<h2 class="h2">%s</h2><p>%s</p>' % (esc(t(WORK_PRICE_NOTE['h'], lang)),
                                                    esc(t(WORK_PRICE_NOTE['body'], lang)))
            + '<p class="section-note">%s</p>' % esc(t(WORK_PRIVACY, lang))
            + '<p class="work-cta"><a class="btn" href="%s">%s</a></p>'
              % (href(lang, 'request/', depth) + '#' + WORK_ANCHOR[key], esc(t(WORK_CTA, lang))))
    return (head(lang, depth, title + ' — ' + SITE['brand']['name'], t(p['lede'], lang), 'page-work',
                 path=path,
                 ld=ld_crumb([(SITE['brand']['name'], page_url(prefix(lang))),
                              (t(p['eyebrow'], lang), None), (title, None)]))
            + tpl.header(lang, depth, '', 'work/%s/index.html' % key, lab)
            + '<main>' + SPRITE + '<div class="wrap"><div class="work-col">'
            + tpl.article_head(lang, depth,
                               [(t(p['eyebrow'], lang), None), (title, None)],
                               title, t(p['lede'], lang), '').replace('<div class="meta-row"></div>', '')
            + '<section class="section"><div class="work-body">' + body + '</div></section>'
            + '</div></div></main>'
            + tpl.footer(lang, depth, lab))


# ---------------------------------------------------------------- main
WORK_PAGES = {
    'new-ea': {
        'title': {'en': 'A new expert advisor, indicator or script',
                  'ar': 'مستشار أو مؤشر أو سكربت جديد'},
        'eyebrow': {'en': 'The work', 'ar': 'العمل'},
        'lede': {
            'en': 'Written in MQL4 or MQL5 from your specification, and delivered as full source that stays yours. An EA that trades, an indicator that plots, or a script that does one thing on the chart.',
            'ar': 'مكتوب بـ MQL4 أو MQL5 من مواصفاتك، ويُسلَّم كودًا كاملًا يبقى لك. مستشار يتداول، أو مؤشر يرسم، أو سكربت يفعل شيئًا واحدًا على الرسم.'},
        'what_h': {'en': 'What the work is', 'ar': 'ما هو العمل'},
        'what': {
            'en': 'The file is written for you, not adapted from something I sell. You describe what it should do; I write it in MQL4 or MQL5 and hand you the source. The source is yours, so the file is yours to keep and to change later.',
            'ar': 'الملف يُكتب لك، ولا يُقتبس من شيء أبيعه. تصف ما يجب أن يفعله، وأكتبه بـ MQL4 أو MQL5 وأسلّمك الكود المصدري. والكود لك، فتحتفظ بالملف وتغيّره لاحقًا كما تريد.'},
        'need_h': {'en': 'What I need from you to start', 'ar': 'ما أحتاجه منك للبدء'},
        'need': [
            {'en': 'The specification: what it should do, in your own words. One sentence is enough to start.',
             'ar': 'المواصفات: ما يجب أن يفعله، بكلماتك. جملة واحدة تكفي للبدء.'},
            {'en': 'The platform: MT4 or MT5.', 'ar': 'المنصة: MT4 أو MT5.'},
            {'en': 'The symbol or symbols, and the timeframe it should run on.',
             'ar': 'الرمز أو الرموز، والإطار الزمني الذي سيعمل عليه.'},
            {'en': 'When you would like it.', 'ar': 'الموعد الذي تريده.'},
        ],
        'get_h': {'en': 'What you receive', 'ar': 'ما تستلمه'},
        'get': [
            {'en': 'The source file and the compiled file.', 'ar': 'الملف المصدري والملف المُجمَّع.'},
            {'en': 'A short note of what changed.', 'ar': 'ملاحظة قصيرة بما تغيّر.'},
            {'en': 'New features and unrelated problems are quoted separately.',
             'ar': 'الميزات الجديدة والمشاكل غير المتصلة تُسعَّر منفصلة.'},
        ],
        'time_h': {'en': 'How long it takes', 'ar': 'كم يستغرق'},
        'time': {
            'en': 'I answer within one working day with the scope, the price and the delivery date, and nothing starts before you agree to both. The date is set for each job once I have read the specification: this site does not promise a fixed number of days for a build.',
            'ar': 'أجيب خلال يوم عمل واحد بالنطاق والسعر وموعد التسليم، ولا شيء يبدأ قبل أن توافق على الاثنين. والموعد يُحدَّد لكل عمل حين أقرأ المواصفات: وهذا الموقع لا يعد بعدد أيام ثابت للبناء.'},
        'not_h': {'en': 'What I will not do', 'ar': 'ما لن أفعله'},
        'not': [
            {'en': 'Promise that it will make money. I write the code; what the market does afterwards is not mine to promise.',
             'ar': 'أن أعدك بأنه سيربح. أنا أكتب الكود، وما يفعله السوق بعدها ليس شيئًا أعد به.'},
            {'en': 'Start before you have agreed to the price and the date.',
             'ar': 'أن أبدأ قبل أن توافق على السعر والموعد.'},
            {'en': 'Add features after the quote without telling you the new price first.',
             'ar': 'أن أضيف ميزات بعد الاتفاق دون أن أخبرك بالسعر الجديد أولًا.'},
        ],
        'ex_h': {'en': 'What a job of this kind looks like', 'ar': 'كيف يبدو عمل من هذا النوع'},
        'ex_note': {
            'en': 'Three shapes of work, written to show the scope. They are not case studies: no client work is published on this site.',
            'ar': 'ثلاث صور للعمل، مكتوبة لبيان النطاق. وليست حالات عملاء: لا يُنشر على هذا الموقع أي عمل لعميل.'},
        'ex': [
            {'t': {'en': 'A session-breakout EA', 'ar': 'مستشار اختراق جلسة'},
             'b': {'en': 'Trades the break of a session range once a day, with a stop and a target in points, and closes whatever is still open when the session ends.',
                   'ar': 'يتداول اختراق نطاق الجلسة مرة واحدة في اليوم، بوقف وهدف بالنقاط، ويغلق ما بقي مفتوحًا في نهاية الجلسة.'}},
            {'t': {'en': 'An indicator on a higher timeframe', 'ar': 'مؤشر على إطار أعلى'},
             'b': {'en': 'Reads one timeframe and plots its signal on the chart you are looking at, so the two can be seen together.',
                   'ar': 'يقرأ إطارًا زمنيًا ويعرض إشارته على الرسم الذي تنظر إليه، لترى الاثنين معًا.'}},
            {'t': {'en': 'A script that closes everything', 'ar': 'سكربت يغلق كل شيء'},
             'b': {'en': 'One command that closes every open position on the account at a set time, for the days you cannot watch the screen.',
                   'ar': 'أمر واحد يغلق كل صفقة مفتوحة على الحساب في وقت محدد، للأيام التي لا تستطيع متابعة الشاشة فيها.'}},
        ],
    },
    'fix': {
        'title': {'en': 'A change, a fix or an addition to an existing file',
                  'ar': 'تعديل أو إصلاح أو إضافة على ملف موجود'},
        'eyebrow': {'en': 'The work', 'ar': 'العمل'},
        'lede': {
            'en': 'Something in your file does not work, or you want a break-even, a trailing stop, a time filter, lot size rules or an extra entry condition. I work on your source file.',
            'ar': 'شيء في ملفك لا يعمل، أو تريد إضافة نقطة التعادل أو التريلينغ ستوب أو فلتر وقت أو قواعد لحجم اللوت أو شرط دخول إضافي. أعمل على ملفك المصدري.'},
        'what_h': {'en': 'What the work is', 'ar': 'ما هو العمل'},
        'what': {
            'en': 'I work on the file you own: I open the .mq4 or the .mq5, find where the behaviour comes from, and change that place. The file stays yours, and the change is written inside your own code.',
            'ar': 'أعمل على الملف الذي تملكه: أفتح ملف mq4 أو mq5، وأجد من أين يأتي السلوك، وأغيّر ذلك الموضع. والملف يبقى لك، والتعديل يُكتب داخل كودك نفسه.'},
        'need_h': {'en': 'What I need from you to start', 'ar': 'ما أحتاجه منك للبدء'},
        'need': [
            {'en': 'The source file: the .mq4 or .mq5, not a compiled EX4 or EX5. A compiled file cannot be edited.',
             'ar': 'الملف المصدري: mq4 أو mq5، لا ملف مُجمَّع بصيغة EX4 أو EX5. فالملف المُجمَّع لا يمكن تعديله.'},
            {'en': 'What it does now.', 'ar': 'ما يفعله الآن.'},
            {'en': 'What it should do instead.', 'ar': 'وما يجب أن يفعله بدلًا من ذلك.'},
            {'en': 'One sentence each is enough.', 'ar': 'جملة واحدة لكل منهما تكفي.'},
        ],
        'get_h': {'en': 'What you receive', 'ar': 'ما تستلمه'},
        'get': [
            {'en': 'The source file and the compiled file.', 'ar': 'الملف المصدري والملف المُجمَّع.'},
            {'en': 'A short note of what changed.', 'ar': 'ملاحظة قصيرة بما تغيّر.'},
            {'en': 'If I cannot fix the fault we agreed on, you pay nothing for that job: it is not delivered and it is not charged.',
             'ar': 'وإن لم أستطع إصلاح العطل الذي اتفقنا عليه، فلا تدفع شيئًا عن ذلك العمل: لم يُسلَّم ولم يُحتسب.'},
        ],
        'time_h': {'en': 'How long it takes', 'ar': 'كم يستغرق'},
        'time': {
            'en': 'I answer within one working day with the scope, the price and the delivery date, and nothing starts before you agree to both. The date is set for each job once I have read the file: this site does not promise a fixed number of days for a change.',
            'ar': 'أجيب خلال يوم عمل واحد بالنطاق والسعر وموعد التسليم، ولا شيء يبدأ قبل أن توافق على الاثنين. والموعد يُحدَّد لكل عمل حين أقرأ الملف: وهذا الموقع لا يعد بعدد أيام ثابت للتعديل.'},
        'not_h': {'en': 'What I will not do', 'ar': 'ما لن أفعله'},
        'not': [
            {'en': 'Work from a compiled EX4 or EX5 on its own. The source is what I edit.',
             'ar': 'أن أعمل على ملف مُجمَّع بصيغة EX4 أو EX5 وحده. الكود المصدري هو ما أعدّله.'},
            {'en': 'Charge for a fault I could not fix.', 'ar': 'أن أتقاضى عن عطل لم أستطع إصلاحه.'},
            {'en': 'Treat a new feature as part of the fix without quoting it separately.',
             'ar': 'أن أعدّ ميزة جديدة جزءًا من الإصلاح دون تسعيرها منفصلة.'},
        ],
        'ex_h': {'en': 'What a job of this kind looks like', 'ar': 'كيف يبدو عمل من هذا النوع'},
        'ex_note': {
            'en': 'Three shapes of work, written to show the scope. They are not case studies: no client work is published on this site.',
            'ar': 'ثلاث صور للعمل، مكتوبة لبيان النطاق. وليست حالات عملاء: لا يُنشر على هذا الموقع أي عمل لعميل.'},
        'ex': [
            {'t': {'en': 'Two positions where there should be one', 'ar': 'صفقتان حيث يجب أن تكون واحدة'},
             'b': {'en': 'The entry condition is checked before the order is sent and not again at the moment it goes, so a spread that widens at the open lets a second one through.',
                   'ar': 'شرط الدخول يُفحص قبل إرسال الأمر ولا يُفحص مرة أخرى لحظة إرساله، فيمرّ أمر ثانٍ حين يتسع السبريد عند الافتتاح.'}},
            {'t': {'en': 'A break-even that never moves the stop', 'ar': 'نقطة تعادل لا تحرّك الوقف'},
             'b': {'en': 'It measures points against the current price instead of against the entry, so the condition is never true.',
                   'ar': 'تقيس النقاط على السعر الحالي بدل قياسها على سعر الدخول، فلا يتحقق الشرط أبدًا.'}},
            {'t': {'en': 'Positions held over the weekend', 'ar': 'صفقات تبقى فوق عطلة الأسبوع'},
             'b': {'en': 'A time filter that closes them on Friday evening, instead of a stop that the gap on Sunday opens straight through.',
                   'ar': 'فلتر وقت يغلقها مساء الجمعة، بدل وقف تفتحه فجوة الأحد مباشرة.'}},
        ],
    },
    'conversion': {
        'title': {'en': 'MQL4 to MQL5, or MQL5 to MQL4', 'ar': 'تحويل بين MQL4 و MQL5'},
        'eyebrow': {'en': 'The work', 'ar': 'العمل'},
        'lede': {
            'en': 'A conversion in either direction, from your source file: full source in, full source out.',
            'ar': 'تحويل في أي اتجاه، من ملفك المصدري: الكود كاملًا دخولًا وخروجًا.'},
        'what_h': {'en': 'What the work is', 'ar': 'ما هو العمل'},
        'what': {
            'en': 'MT4 and MT5 do not use the same calls. Orders are handled differently, indicators are read differently, and some functions have no equivalent at all. A conversion is going through the file and replacing those parts so it runs on the other platform, inside your own source.',
            'ar': 'لا تستخدم MT4 وMT5 الأوامر نفسها. فالأوامر تُدار بطرق مختلفة، والمؤشرات تُقرأ بطرق مختلفة، وبعض الدوال لا مقابل لها أصلًا. والتحويل هو المرور على الملف واستبدال هذه المواضع ليعمل على المنصة الأخرى، داخل كودك أنت.'},
        'need_h': {'en': 'What I need from you to start', 'ar': 'ما أحتاجه منك للبدء'},
        'need': [
            {'en': 'The source file, for the platform it runs on now: the .mq4 or .mq5, not a compiled EX4 or EX5. A conversion is written inside the code, so a compiled file cannot be converted on its own.',
             'ar': 'الملف المصدري، للمنصة التي يعمل عليها الآن: mq4 أو mq5، لا ملف مُجمَّع بصيغة EX4 أو EX5. فالتحويل يُكتب داخل الكود، والملف المُجمَّع لا يمكن تحويله وحده.'},
            {'en': 'The direction: MQL4 to MQL5, or MQL5 to MQL4.',
             'ar': 'الاتجاه: من MQL4 إلى MQL5، أو من MQL5 إلى MQL4.'},
            {'en': 'What the file does, so the converted version can be checked against it.',
             'ar': 'وما يفعله الملف، لتُراجَع النسخة المحوَّلة عليه.'},
        ],
        'get_h': {'en': 'What you receive', 'ar': 'ما تستلمه'},
        'get': [
            {'en': 'The source file and the compiled file, for the platform you are moving to.',
             'ar': 'الملف المصدري والملف المُجمَّع، للمنصة التي تنتقل إليها.'},
            {'en': 'A short note of what changed.', 'ar': 'ملاحظة قصيرة بما تغيّر.'},
            {'en': 'New features and unrelated problems are quoted separately.',
             'ar': 'الميزات الجديدة والمشاكل غير المتصلة تُسعَّر منفصلة.'},
        ],
        'time_h': {'en': 'How long it takes', 'ar': 'كم يستغرق'},
        'time': {
            'en': 'I answer within one working day with the scope, the price and the delivery date, and nothing starts before you agree to both. The date is set for each job once I have read the file: this site does not promise a fixed number of days for a conversion.',
            'ar': 'أجيب خلال يوم عمل واحد بالنطاق والسعر وموعد التسليم، ولا شيء يبدأ قبل أن توافق على الاثنين. والموعد يُحدَّد لكل عمل حين أقرأ الملف: وهذا الموقع لا يعد بعدد أيام ثابت للتحويل.'},
        'not_h': {'en': 'What I will not do', 'ar': 'ما لن أفعله'},
        'not': [
            {'en': 'Convert from a compiled file. Source in, source out.',
             'ar': 'أن أحوّل من ملف مُجمَّع. الكود كاملًا دخولًا وخروجًا.'},
            {'en': 'Promise that the result in the market stays the same.',
             'ar': 'أن أعد بأن نتيجة السوق ستبقى كما هي.'},
            {'en': 'Fold new features into the conversion without quoting them separately.',
             'ar': 'أن أضمّ ميزات جديدة إلى التحويل دون تسعيرها منفصلة.'},
        ],
        'ex_h': {'en': 'What a job of this kind looks like', 'ar': 'كيف يبدو عمل من هذا النوع'},
        'ex_note': {
            'en': 'Three shapes of work, written to show the scope. They are not case studies: no client work is published on this site.',
            'ar': 'ثلاث صور للعمل، مكتوبة لبيان النطاق. وليست حالات عملاء: لا يُنشر على هذا الموقع أي عمل لعميل.'},
        'ex': [
            {'t': {'en': 'An MT4 grid EA', 'ar': 'مستشار شبكة على MT4'},
             'b': {'en': 'It sends and selects orders directly; on MT5 the same job is done through positions, and that is the part the conversion rewrites.',
                   'ar': 'يرسل الأوامر ويختارها مباشرة؛ وعلى MT5 يُؤدّى العمل نفسه عبر الصفقات، وهذا هو الجزء الذي يعيد التحويل كتابته.'}},
            {'t': {'en': 'An indicator that reads another indicator', 'ar': 'مؤشر يقرأ مؤشرًا آخر'},
             'b': {'en': 'On MT4 it reads the other one through iCustom; on MT5 the same reading goes through an indicator handle.',
                   'ar': 'على MT4 يقرأ الآخر عبر iCustom؛ وعلى MT5 يمرّ القراءة نفسها عبر مقبض مؤشر.'}},
            {'t': {'en': 'A script that reads symbol settings', 'ar': 'سكربت يقرأ إعدادات الرمز'},
             'b': {'en': 'On MT4 it asks MarketInfo for the digits, the spread and the lot step; on MT5 those answers come from the symbol functions that replaced it.',
                   'ar': 'على MT4 يسأل MarketInfo عن الخانات والسبريد وخطوة اللوت؛ وعلى MT5 تأتي هذه الإجابات من دوال الرمز التي حلّت مكانها.'}},
        ],
    },
}

WORK_PRICE_NOTE = {
    'h': {'en': 'The price', 'ar': 'السعر'},
    'body': {
        'en': 'The price is quoted after I have read what you send: it depends on what the file has to do. There is no price on this page, and nothing is charged before you agree to it.',
        'ar': 'السعر يُعطى بعد أن أقرأ ما ترسله: فهو يعتمد على ما يجب أن يفعله الملف. ولا سعر على هذه الصفحة، ولا يُحتسب شيء قبل أن توافق عليه.'},
}

WORK_PRIVACY = {
    'en': 'Your work stays private: it is never shared or resold, and a week after delivery, if there is no follow-up, everything is deleted.',
    'ar': 'عملك يبقى خاصًا: لا يُشارك ولا يُباع، وبعد أسبوع من التسليم، إن لم تكن هناك متابعة، يُحذف كل شيء.',
}

WORK_CTA = {'en': 'Send what you have', 'ar': 'أرسل ما لديك'}

# Which draft block on /request/ each kind of work belongs to. The button at the
# foot of a work page opens that page at its own block, so the buyer does not
# pick the kind of work a second time.
WORK_ANCHOR = {'new-ea': 'new', 'fix': 'change', 'conversion': 'convert'}


# ---------------------------------------------------------------- main
# ---------------------------------------------------------------- recommendations
def main():
    argv = sys.argv[1:]
    only = argv[argv.index('--only') + 1] if '--only' in argv else None
    if only == 'calendar':
        # The hourly Action runs only this: it must not touch a single
        # file outside the four pages built from the snapshot.
        for lang in LANGS:
            for name, fn in (('calendar/index.html', build_calendar_page),
                             ('week/index.html', build_week_page)):
                full = prefix(lang) + name
                page = fn(lang, full.count('/'))
                if page is None:
                    print('no snapshot: left %s alone' % full)
                    continue
                print('wrote', os.path.relpath(write(full, page), DIST))
            for ev in cal_curated():
                full = prefix(lang) + 'calendar/%s/index.html' % ev['slug']
                print('wrote', os.path.relpath(write(full, build_event_page(lang, full.count('/'), ev)), DIST))
        return
    if only == 'reco':
        # The daily recommendations Action runs only this: it must not touch a
        # single file outside the two recommendations pages and the four charts
        # they show. Everything else on the site is left exactly as it is.
        for lang in LANGS:
            full = prefix(lang) + 'recommendations/index.html'
            print('wrote', os.path.relpath(write(full, build_recommendations(lang, full.count('/'))), DIST))
        src = os.path.join(ROOT, 'assets/img/reco')
        dst = os.path.join(DIST, 'assets/img/reco')
        if os.path.isdir(src):
            os.makedirs(dst, exist_ok=True)
            for fn in sorted(os.listdir(src)):
                if fn.endswith('.webp'):
                    shutil.copy2(os.path.join(src, fn), os.path.join(dst, fn))
                    print('copied assets/img/reco/' + fn)
        return
    if only == 'news':
        # The hourly news Action runs only this: it must not touch a single
        # file outside the two news pages.
        import news as N
        for lang in LANGS:
            full = prefix(lang) + 'news/index.html'
            page = N.build_news_page(lang, full.count('/'))
            if page is None:
                print('no snapshot: left %s alone' % full)
                continue
            print('wrote', os.path.relpath(write(full, page), DIST))
        return
    if os.path.isdir(DIST):
        shutil.rmtree(DIST)
    os.makedirs(DIST, exist_ok=True)
    copy_assets()
    written = []
    for lang in LANGS:
        pages = [
            ('index.html', build_home_v2),
            ('ea/index.html', build_catalogue),
            ('strategies/index.html', build_strategies_v2),
            ('request/index.html', build_request_v2),
            ('calendar/index.html', build_calendar_page),
            ('week/index.html', build_week_page),
            ('work/index.html', build_work_index),
            ('how/index.html', lambda l, d: build_section_page(l, d, 'how')),
            ('questions/index.html', lambda l, d: build_section_page(l, d, 'questions')),
            ('recommendations/index.html', build_recommendations),
            ('work/new-ea/index.html', lambda l, d: build_work_page(l, d, 'new-ea')),
            ('work/fix/index.html', lambda l, d: build_work_page(l, d, 'fix')),
            ('work/conversion/index.html', lambda l, d: build_work_page(l, d, 'conversion')),
        ]
        for path, fn in pages:
            full = prefix(lang) + path
            depth = full.count('/')
            page = fn(lang, depth)
            if page is None:
                print('skipped', full, '(no snapshot)')
                continue
            written.append(write(full, page))
        import news as N
        full = prefix(lang) + 'news/index.html'
        page = N.build_news_page(lang, full.count('/'))
        if page is None:
            print('skipped', full, '(no snapshot)')
        else:
            written.append(write(full, page))
        for ea in EAS:
            if not ea_available(lang, ea):
                continue
            full = prefix(lang) + 'ea/%s/index.html' % ea['slug']
            globals()['_PAGE'] = 'ea/%s/index.html' % ea['slug']
            written.append(write(full, (build_ea_v4 if (EA_SHAPE == 'v4' and ea['slug'] in EAS_SHORT) else build_ea_v2)(lang, full.count('/'), ea)))
        for st in STRATS:
            full = prefix(lang) + 'strategies/%s/index.html' % st['slug']
            globals()['_PAGE'] = 'strategies/%s/index.html' % st['slug']
            written.append(write(full, build_strategy_v2(lang, full.count('/'), st)))
        for slug in LEGAL_DOCS:
            full = prefix(lang) + '%s/index.html' % slug
            written.append(write(full, build_legal(lang, full.count('/'), slug)))
        for ev in cal_curated():
            full = prefix(lang) + 'calendar/%s/index.html' % ev['slug']
            written.append(write(full, build_event_page(lang, full.count('/'), ev)))
    # The old build used /ea/<slug>.html for every product. Those addresses are
    # in Telegram posts and video descriptions, so each one gets a small page
    # that sends the visitor to the same product here, at whichever address this
    # build is for. It runs for every build, so the two trees never disagree.
    subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'make_redirects.py'),
                    SITE_URL, DIST], check=False)
    write('robots.txt', 'User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n' % SITE_URL)
    written.append(write('404.html', build_404()))
    write('sitemap.xml', build_sitemap())
    open(os.path.join(DIST, '.nojekyll'), 'w').close()
    for w in written:
        print('wrote', os.path.relpath(w, DIST))



# ---------------------------------------------------------------- EA pages
VIDEOS = json.load(open(os.path.join(ROOT, 'data/eas-video.json'), encoding='utf-8'))
# His own explanation of every input, read out of each product's MQL5
# description by tools/extract_settings.py. Unchanged, and only for the
# products whose description has such a section.
SETTINGS = json.load(open(os.path.join(ROOT, 'data/ea-settings.json'), encoding='utf-8'))
# The pages Samir has finished: his rule is that a page is complete when its
# cover is made, and a complete page carries the short description, the
# settings, the MQL5 link and the video, and nothing else. One entry per page
# here turns the settings table and the video on for that product; a product
# that is not listed keeps the simpler page it has today.
FINISHED = json.load(open(os.path.join(ROOT, 'data/ea-finished.json'), encoding='utf-8'))
# The same explanations in Arabic, one entry per product keyed by the input name
# exactly as MQL5 spells it. A row with no entry here stays in English rather
# than being guessed at.
try:
    SETTINGS_AR = json.load(open(os.path.join(ROOT, 'data/ea-settings-ar.json'), encoding='utf-8'))
except FileNotFoundError:
    SETTINGS_AR = {}
try:
    EAS_AR = json.load(open(os.path.join(ROOT, 'data/eas-ar.json'), encoding='utf-8'))
except FileNotFoundError:
    EAS_AR = {}
# The one risk sentence under the buy panel. The words live in data/ea-risk.json
# so they change without touching this file; {link} becomes a link to /risk/.
EA_RISK = json.load(open(os.path.join(ROOT, 'data/ea-risk.json'), encoding='utf-8'))


def ea_risk_html(lang, depth):
    r = EA_RISK[lang]
    link = '<a href="%s">%s</a>' % (href(lang, r['link_href'], depth), esc(r['link_text']))
    return esc(r['text']).replace(esc('{link}'), link)


def ar_heading(text, lang, fallback):
    """A table group heading on an Arabic page. The words are his and live in
    data/ea-settings-ar.json under "_headings", keyed by the English heading they
    replace. Without an entry the page keeps the heading it prints today."""
    if lang != 'ar':
        return text
    got = SETTINGS_AR.get('_headings') or {}
    return got.get(text) or fallback

ALLOWED = {'p', 'ul', 'ol', 'li', 'strong', 'em', 'br', 'h2'}


def clean_html(raw):
    """His own product copy, kept as structure but stripped to a small, safe
    tag set. Nothing is interpreted: it is content, not instructions."""
    s = re.sub(r'<(script|style)[^>]*>.*?</\1>', '', raw, flags=re.S | re.I)
    s = s.replace('\x01', '').replace('\x02', '')
    s = re.sub(r'<h2[^>]*>', '\x01', s, flags=re.I)
    s = re.sub(r'</h2>', '\x02', s, flags=re.I)
    s = re.sub(r'<h3[^>]*>', '<h2>', s, flags=re.I)
    s = re.sub(r'</h3>', '</h2>', s, flags=re.I)
    # drop the plain-text product name that precedes the first block
    s = re.sub(r'^\s*[^<]+', '', s, count=1)

    def repl(m):
        closing, tag = m.group(1), m.group(2).lower()
        if tag not in ALLOWED:
            return ''
        return ('</%s>' % tag) if closing else ('<%s>' % tag)

    s = re.sub(r'<\s*(/?)\s*([a-zA-Z0-9]+)[^>]*>', repl, s)
    s = s.replace('\x01', '<p class="sub">').replace('\x02', '</p>')
    s = re.sub(r'<p>\s*</p>', '', s)
    return s.strip()


def ea_content(lang, ea):
    if lang == 'ar':
        return EAS_AR.get(ea['slug'])
    return {'html': clean_html(ea['desc_en_html'])}


def ea_available(lang, ea):
    if lang == 'en':
        return True
    return ea['slug'] in EAS_AR


def build_ea(lang, depth, ea):
    content = ea_content(lang, ea)
    if not content:
        return None
    name = ea['name']
    fam = t(SITE['families'][ea['family']]['name'], lang)
    market = MARKET_LABEL[ea['markets'][0]][lang]
    blurb = t({'en': ea['blurb_en'], 'ar': ea['blurb_ar']}, lang)
    body = content.get('html') or ''
    if lang == 'ar' and content.get('sections'):
        body = ''.join(f'<h2>{esc(sec["h"])}</h2>' + ''.join(f'<p>{esc(p)}</p>' for p in sec['paras'])
                       for sec in content['sections'])
    vid = VIDEOS.get(ea['slug'])
    video = ''
    if vid:
        poster = asset('assets/img/ea-video/%s.webp' % ea['slug'], depth)
        label = {'en': 'Play the video', 'ar': 'شغّل الفيديو'}[lang]
        video = f'''<figure class="video-block">
  <button class="video-facade" type="button" data-video="{vid}" aria-label="{esc(label)}: {esc(name)}">
    <img src="{poster}" alt="" width="1280" height="720" loading="lazy" decoding="async">
    <span class="video-play" aria-hidden="true"></span>
    <span class="video-label">{esc(label)}</span>
  </button>
</figure>'''
    buy = {'en': 'See it on the MQL5 Market', 'ar': 'شاهده على سوق MQL5'}[lang]
    buy_note = {'en': 'The licence and the activation limit are handled by MQL5.',
                'ar': 'الرخصة وحد التنشيط تُدار من MQL5.'}[lang]
    strat = next((st for st in STRATS if st.get('family') == ea['family']), None)
    strat_link = ''
    if strat:
        strat_link = f'''<p class="aside-link"><a href="{href(lang, 'strategies/' + strat['slug'] + '/', depth)}">{esc(t(strat['title'], lang))} →</a><span>{'The strategy behind it' if lang == 'en' else 'الاستراتيجية التي تقف خلفه'}</span></p>'''
    cta_title = {'en': 'Want it changed, or built for your own account?', 'ar': 'تريد تعديله، أو نسخة لحسابك؟'}[lang]
    cta_body = {'en': 'Send me a message with what you want different, and I will answer within one working day with a price and a date.',
                'ar': 'أرسل لي رسالة بما تريده مختلفًا، وأجيب خلال يوم عمل واحد بالسعر والموعد.'}[lang]
    cta_msg = {'en': 'Hello Samir, I am looking at %s on your site. I would like: ...' % name,
               'ar': 'مرحبًا سمير، أطّلع على %s في موقعك. وأريد: ...' % name}[lang]
    cta_btn = {'en': 'Message me on Telegram', 'ar': 'راسلني على تيليجرام'}[lang]
    return (head(lang, depth, name + ' — ' + SITE['brand']['name'], blurb, 'page-ea')
            + header(lang, depth, 'eas', 'ea/%s/index.html' % ea['slug'])
            + f'''<article>
  <div class="wrap">
    <div class="article-head">
      <p class="crumbs"><a href="{href(lang, '', depth)}">{'Home' if lang == 'en' else 'الرئيسية'}</a><span aria-hidden="true">/</span><a href="{href(lang, 'ea/', depth)}">{esc(t(SITE['nav'][1]['label'], lang))}</a><span aria-hidden="true">/</span><span>{esc(name)}</span></p>
      <h1>{esc(name)}</h1>
      <p class="summary">{esc(blurb)}</p>
      <div class="article-meta"><span>{ea['platform']}</span><span>{esc(fam)}</span><span>{esc(market)}</span></div>
    </div>
  </div>
  <div class="wrap ea-layout">
    <div>
      {video}
      <div class="prose">{body}</div>
    </div>
    <aside class="ea-aside">
      <div class="aside-box">
        <p class="aside-k">{'Where to get it' if lang == 'en' else 'من أين تحصل عليه'}</p>
        <a class="btn" href="{esc(ea['url'])}" rel="noopener" target="_blank">{esc(buy)}</a>
        <p class="aside-note">{esc(buy_note)}</p>
        {strat_link}
      </div>
    </aside>
  </div>
  <div class="wrap">
    <aside class="cta-band">
      <h2>{esc(cta_title)}</h2>
      <p>{esc(cta_body)}</p>
      <a class="btn" href="{esc(tg_link(cta_msg))}" rel="noopener" target="_blank">{esc(cta_btn)}</a>
    </aside>
  </div>
</article>
'''
            + footer(lang, depth)
            + script(lang, depth, 'video.js'))



# ---------------------------------------------------------------- v2 renderers
import tpl


def _wire_tpl():
    tpl.SITE, tpl.EAS, tpl.STRATS = SITE, EAS, STRATS
    tpl.SPRITE = SPRITE
    tpl.tg_link, tpl.href, tpl.asset = tg_link, href, asset
    tpl.rel, tpl.esc, tpl.t, tpl.prefix = rel, esc, t, prefix


def nav_labels(lang):
    return {'eas': t(SITE['nav'][1]['label'], lang),
            'strategies': t(SITE['nav'][0]['label'], lang),
            'request': {'en': 'Request', 'ar': 'اطلب'}[lang]}


def section_head(no, heading, note=''):
    note_html = f'<p class="section-note">{esc(note)}</p>' if note else ''
    return f'''<div class="section-head"><span class="section-no">{esc(no)}</span><h2 class="h2">{esc(heading)}</h2>{note_html}</div>'''


def _rm(st, lang):
    rm = st['read_minutes']
    return rm[lang] if isinstance(rm, dict) else rm


def _rich(s):
    """Escape, then turn `backticked` runs into the designer's inline code span."""
    return re.sub(r'`([^`]+)`', r'<code class="code">\1</code>', esc(s))


def _lead_split(s):
    m = re.match(r'^\*\*(.+?)\*\*\s*(.*)$', s, re.S)
    if m:
        return m.group(1), m.group(2)
    return None, s


def _strategy_blocks(blocks, lang, first_lede=False):
    """One section's blocks: prose on the reading column, tables at wrap width."""
    prose, tables, n_p = '', '', 0
    for b in blocks:
        if b['type'] == 'table':
            head = ''.join('<th>%s</th>' % _rich(t(h, lang)) for h in b['head'])
            rows = ''.join('<tr>%s</tr>' % ''.join('<td>%s</td>' % _rich(t(c, lang)) for c in r)
                           for r in b['rows'])
            tables += ('<div class="table-wrap"><table class="spec"><caption>%s</caption>'
                       '<thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>'
                       % (esc(t(b['caption'], lang)), head, rows))
        elif b['type'] == 'ol':
            items = ''
            for i, it in enumerate(b['items']):
                lead, rest = _lead_split(t(it, lang))
                items += ('<li class="step"><div class="step-no">%02d</div><div><p>%s%s</p></div></li>'
                          % (i + 1, ('<strong>%s</strong> ' % _rich(lead)) if lead else '', _rich(rest)))
            prose += '<ol class="steps">' + items + '</ol>'
        elif b['type'] == 'ul':
            prose += '<ul>' + ''.join('<li>%s%s</li>' % (('<strong>%s</strong> ' % _rich(_lead_split(t(i, lang))[0])) if _lead_split(t(i, lang))[0] else '', _rich(_lead_split(t(i, lang))[1])) for i in b['items']) + '</ul>'
        else:
            lead = b.get('lead')
            lead_txt = t(lead, lang) if lead else None
            body = t(b.get('text', {'en': '', 'ar': ''}), lang)
            cls = ' class="lede-p"' if (first_lede and n_p == 0) else ''
            prose += '<p%s>%s%s</p>' % (cls, ('<strong>%s</strong> ' % _rich(lead_txt)) if lead_txt else '', _rich(body))
            n_p += 1
    return prose, tables


def build_strategy_v2(lang, depth, st):
    _wire_tpl()
    title = t(st['title'], lang)
    summary = t(st['summary'], lang)
    lab = nav_labels(lang)
    S = st['sections']
    rm = st['read_minutes']
    rm = rm[lang] if isinstance(rm, dict) else rm
    eas = [e for e in EAS if e['slug'] in (st.get('eas') or [])]
    n_ea = len(eas) or len([e for e in EAS if e['family'] == st['family']])
    spec = st.get('specimen', {})
    video = st.get('video') or None

    def specimen_cell(label, value):
        return f'<div><dt>{esc(label)}</dt><dd>{esc(value)}</dd></div>'

    specimen = '<dl class="specimen">' + ''.join([
        specimen_cell({'en': 'Method', 'ar': 'الطريقة'}[lang], t(spec['method'], lang)),
        specimen_cell({'en': 'Runs on', 'ar': 'يعمل على'}[lang], t(spec['runs'], lang)),
        specimen_cell({'en': 'Market', 'ar': 'السوق'}[lang], t(spec['market'], lang)),
        specimen_cell({'en': 'Products', 'ar': 'المنتجات'}[lang],
                      t(spec['products'], lang) if spec.get('products') else f'{n_ea} ' + {'en': 'expert advisors', 'ar': 'مستشارًا'}[lang]),
    ]) + '</dl>'

    sections_html = ''
    for i, sec in enumerate(S):
        label = t(sec['no'], lang) if sec.get('no') else {'en': 'Section', 'ar': 'قسم'}[lang] + ' %d' % (i + 1)
        head_html = section_head(label, t(sec['heading'], lang))
        if st.get('works') and i == 2 and any(b['type'] == 'p' for b in sec['blocks']):
            breaks_ps = ''.join('<p>%s%s</p>' % (('<strong>%s</strong> ' % _rich(_lead_split(t(b['text'], lang))[0])) if _lead_split(t(b['text'], lang))[0] else '', _rich(_lead_split(t(b['text'], lang))[1])) for b in sec['blocks'] if b['type'] == 'p')
            breaks_ul = ''
            for b in sec['blocks']:
                if b['type'] == 'ul':
                    breaks_ul = '<ul>' + ''.join('<li>%s</li>' % _rich(t(it, lang)) for it in b['items']) + '</ul>'
            works_items = ''.join('<p>%s</p>' % _rich(t(w, lang)) for w in st.get('works', []))
            body_html = ('<div class="wb"><div class="wb-block wb-works"><p class="wb-tag">%s</p>%s</div>'
                         '<div class="wb-block wb-breaks"><p class="wb-tag">%s</p>%s%s</div></div>'
                         % ({'en': 'It works when', 'ar': 'تنجح حين'}[lang], works_items,
                            {'en': 'It breaks when', 'ar': 'تنكسر حين'}[lang], breaks_ps, breaks_ul))
        else:
            prose, tables = _strategy_blocks(sec['blocks'], lang, first_lede=(i == 0))
            body_html = ('<div class="prose">%s</div>' % prose if prose else '')
            if tables:
                if st.get('note'):
                    body_html += '<div class="prose"><p>%s</p></div>' % _rich(t(st['note'], lang))
                body_html += tables
        sections_html += '<section class="section">%s%s</section>' % (head_html, body_html)

    figs = st.get('figures') or []
    diagrams = [f for f in figs if f.get('kind') == 'diagram']
    charts = [f for f in figs if f.get('kind') != 'diagram']

    def fig_html(items, offset):
        return ''.join(tpl.figure('%02d' % (offset + i), asset(f['src'], depth),
                                  asset(f['portrait'], depth) if f.get('portrait') else '',
                                  t(f['alt'], lang), t(f['caption'], lang), t(f['tag'], lang))
                       for i, f in enumerate(items))

    figures_html = ''
    if diagrams:
        figures_html += '<section class="section"><figure class="figs figs--wide">%s</figure></section>' % fig_html(diagrams, 1)
    if charts:
        figures_html += '<section class="section"><figure class="figs figs--wide">%s</figure></section>' % fig_html(charts, len(diagrams) + 1)

    video_html = ''
    if video:
        video_html = ('<section class="section"><div class="section-head"><span class="section-no">%s</span>'
                      '<h2 class="h2">%s</h2></div>%s</section>'
                      % ({'en': 'Watch', 'ar': 'شاهد'}[lang], {'en': 'The video', 'ar': 'الفيديو'}[lang],
                         tpl.video_plate(lang, depth, st)))

    ea_rows = ''
    for e in eas:
        ea_rows += ('<a class="row row-wide" href="%s"><span class="row-plate"><img src="%s" width="120" height="120" alt="" loading="lazy" decoding="async"></span>'
                    '<span class="row-body"><span class="row-top"><span class="row-name">%s</span>'
                    '<span class="row-meta">%s</span></span></span></a>'
                    % (href(lang, 'ea/' + e['slug'] + '/', depth),
                       asset('assets/img/plates/%s.webp' % e['slug'], depth),
                       esc(e['name']),
                       esc('%s · %s' % (e['platform'], t(SITE['families'][e['family']]['name'], lang)))))
    ea_all = st.get('eas_all') or {}
    ea_list_html = ''
    if ea_rows:
        ea_list_html = ('<section class="section"><div class="section-head"><span class="section-no">%s</span>'
                        '<h2 class="h2">%s</h2></div><div class="index">%s</div>%s</section>'
                        % ({'en': 'Products', 'ar': 'المنتجات'}[lang],
                           {'en': 'The expert advisors on this page', 'ar': 'المستشارات على هذه الصفحة'}[lang],
                           ea_rows,
                           ('<div class="prose"><p><a href="%s">%s →</a></p></div>'
                            % (href(lang, ea_all['href'], depth), esc(t(ea_all['label'], lang)))) if ea_all else ''))

    cta = st['cta']
    msg = t(cta['message'], lang)
    page = 'strategies/%s/index.html' % st['slug']
    meta_bits = '<span><b>%d</b> %s</span>' % (rm, {'en': 'min read', 'ar': 'دقائق قراءة'}[lang])
    if video:
        meta_bits += ('<span class="dot">|</span><span class="play"><svg width="14" height="14" aria-hidden="true">'
                      '<use href="#i-play"/></svg> %s</span>' % {'en': 'video', 'ar': 'فيديو'}[lang])
    meta_bits += ('<span class="dot">|</span><span><b>%d</b> %s</span>'
                  % (n_ea, {'en': 'products', 'ar': 'منتجًا'}[lang]))
    body = (head(lang, depth, title + ' — ' + SITE['brand']['name'], summary, 'page-strategy', 'index',
                 path=prefix(lang) + page,
                 ld=ld_crumb([(SITE['brand']['name'], page_url(prefix(lang))),
                              (lab['strategies'], page_url(prefix(lang) + 'strategies/')), (title, None)]))
            + tpl.header(lang, depth, 'strategies', page, lab)
            + '<main>' + SPRITE + f'''
<div class="wrap">
  <div class="article-head">
    {tpl.crumb(lang, depth, [(lab['strategies'], href(lang, 'strategies/', depth)), (t(st['kicker'], lang), None)])}
    <h1 class="h1">{esc(title)}</h1>
    <p class="standfirst">{esc(summary)}</p>
    <div class="meta-row">
      {meta_bits}
    </div>
    {specimen}
  </div>
  {sections_html}
  {figures_html}
  {video_html}
  <section class="section">
    <div class="cta">
      <p class="cta-kicker">{'Have it built' if lang == 'en' else 'اطلب بناؤها'}</p>
      <h2>{esc(t(cta['title'], lang))}</h2>
      <p>{esc(t(cta['body'], lang))}</p>
      <a class="btn" href="{esc(tg_link(msg))}" rel="noopener" target="_blank">{esc(t(cta['button'], lang))} <span class="ar" aria-hidden="true"><svg width="16" height="16"><use href="#i-arrow-up-right"/></svg></span></a>
      <p class="btn-note">{'Opens Telegram with the message written. Nothing is sent until you send it.' if lang == 'en' else 'يفتح تيليجرام والرسالة مكتوبة. ولا يُرسل شيء حتى ترسله أنت.'}</p>
    </div>
  </section>
  {ea_list_html}
  <section class="section">
    <nav class="next-nav">
      <div><p class="lbl">{'The products' if lang == 'en' else 'المنتجات'}</p><a href="{href(lang, 'ea/', depth)}">{esc(lab['eas'])} →</a></div>
      <div class="to"><p class="lbl">{'All strategies' if lang == 'en' else 'كل الاستراتيجيات'}</p><a href="{href(lang, 'strategies/', depth)}">{esc(lab['strategies'])} →</a></div>
    </nav>
  </section>
</div>
'''
            + '</main>' + tpl.footer(lang, depth, lab))
    return body



def build_ea_v2(lang, depth, ea):
    _wire_tpl()
    content = ea_content(lang, ea)
    if not content:
        return None
    name = ea['name']
    lab = nav_labels(lang)
    fam = t(SITE['families'][ea['family']]['name'], lang)
    market = MARKET_LABEL[ea['markets'][0]][lang]
    blurb = t({'en': ea['blurb_en'], 'ar': ea['blurb_ar']}, lang)
    body = content.get('html') or ''
    if lang == 'ar' and content.get('sections'):
        body = ''.join('<h3>%s</h3>' % esc(sec['h']) + ''.join('<p>%s</p>' % esc(p) for p in sec['paras'])
                       for sec in content['sections'])
    vid = VIDEOS.get(ea['slug'])
    video = ''
    if vid:
        vst = {'video': {'id': vid, 'poster': 'assets/img/ea-video/%s.webp' % ea['slug'],
                         'title': {'en': name, 'ar': name},
                         'caption': {'en': 'My own walkthrough of this expert advisor.',
                                     'ar': 'شرحي أنا لهذا المستشار.'}}}
        video = ('<section class="section"><div class="section-head"><span class="section-no">%s</span>'
                 '<h2 class="h2">%s</h2></div>%s</section>'
                 % ({'en': 'Watch', 'ar': 'شاهد'}[lang], {'en': 'The video', 'ar': 'الفيديو'}[lang],
                    tpl.video_plate(lang, depth, vst)))
    spec = tpl.specimen([
        ({'en': 'Platform', 'ar': 'المنصة'}[lang], ea['platform']),
        ({'en': 'Market', 'ar': 'السوق'}[lang], market),
        ({'en': 'Family', 'ar': 'العائلة'}[lang], fam),
        ({'en': 'Video', 'ar': 'فيديو'}[lang], ('yes' if vid else 'no') if lang == 'en' else ('نعم' if vid else 'لا')),
    ])
    cta = tpl.cta_block(
        {'en': 'Where to get it', 'ar': 'من أين تحصل عليه'}[lang],
        {'en': 'It is sold on the MQL5 Market.', 'ar': 'يُباع على سوق MQL5.'}[lang],
        {'en': 'The licence and the activation limit are handled by MQL5.',
         'ar': 'الرخصة وحد التنشيط تُدار من MQL5.'}[lang],
        {'en': 'Ask me about this one', 'ar': 'اسألني عن هذا المستشار'}[lang],
        tg_link({'en': 'Hello Samir, I am looking at %s on your site. I would like: ...' % name,
                 'ar': 'مرحبًا سمير، أطّلع على %s في موقعك. وأريد: ...' % name}[lang]),
        {'en': 'Opens Telegram with the message written. Nothing is sent until you send it.',
         'ar': 'يفتح تيليجرام والرسالة مكتوبة. ولا يُرسل شيء حتى ترسله أنت.'}[lang])
    nav_items = [({'en': 'The product page', 'ar': 'صفحة المنتج'}[lang], ea['url'], 'MQL5')]
    strat = next((s for s in STRATS if s.get('family') == ea['family']), None)
    if strat:
        nav_items.append(({'en': 'The strategy behind it', 'ar': 'الاستراتيجية التي تقف خلفه'}[lang],
                          href(lang, 'strategies/' + strat['slug'] + '/', depth), t(strat['title'], lang)))
    page_title = name + ' — ' + SITE['brand']['name']
    if lang == 'ar':
        page_title = name + ' — مستشار ميتاتريدر من ' + SITE['brand']['name']
    return (head(lang, depth, page_title, blurb, 'page-ea',
                 path=prefix(lang) + 'ea/%s/index.html' % ea['slug'],
                 ld=ld_crumb([(SITE['brand']['name'], page_url(prefix(lang))),
                              (lab['eas'], page_url(prefix(lang) + 'ea/')), (name, None)])
                    + ld_product(lang, ea, meta_description(lang, prefix(lang) + 'ea/%s/index.html' % slug, text)))
            + tpl.header(lang, depth, 'eas', 'ea/%s/index.html' % ea['slug'], lab)
            + '<main>' + SPRITE + '<div class="wrap">'
            + tpl.article_head(lang, depth, [(lab['eas'], href(lang, 'ea/', depth)), (name, None)],
                               name, blurb, '', spec)
            + '<p class="mql5-link"><a href="' + esc(ea['url']) + '" rel="noopener" target="_blank">'
            + {'en': 'See it on MQL5', 'ar': 'شاهده على MQL5'}[lang] + ' →</a></p>'
            + '<section class="section"><div class="prose">' + body + '</div></section>'
            + video
            + '<section class="section">' + cta + tpl.next_nav(nav_items) + '</section>'
            + '</div></main>' + tpl.footer(lang, depth, lab))


PILOT_EA = {'smart-hedging-armor'}
# 'v2' is the sixteen-section page that is published; 'v4' is the four-things page,
# built and held until the cover artwork lands.
EA_SHAPE = 'v4'
EAS_SHORT = json.load(open(os.path.join(ROOT, 'data/eas-short.json'), encoding='utf-8'))
EAS_REVIEWS = json.load(open(os.path.join(ROOT, 'data/eas-reviews.json'), encoding='utf-8'))

# Nine products whose own artwork already carries MT4 or MT5, so the page adds no
# tag under the cover: a second badge would only repeat what the logo says.
TAGLESS = set()
# The covers are all drawn on one template now, and the badge on the artwork is
# small. The tag under the card is the field that answers "which platform is
# this?", so it is on every card, always: no product is left without one.
# Logos drawn on a white ground, which would read as a lighter rectangle on the
# paper. Multiply lets the white take the paper's colour and leaves the artwork.
WHITE_GROUND = set(json.load(open(os.path.join(ROOT, 'data/cover-white-ground.json'), encoding='utf-8')))


def ld_product(lang, ea, description):
    """The product this page is about, as structured data.

    Nothing on the page is for sale, so the markup carries no offer, no price, no
    availability and no rating: buying happens on MQL5 and the reviews live there.
    A Product without offers is a plain entity to Google, not a rich result, and
    that is what this page is. Every field repeats something the page already
    shows - the name in the h1, the description in the meta description, the
    cover in the hero - so the markup cannot claim more than the page does."""
    cover = ea_cover(ea)
    p = collections.OrderedDict([('@type', 'Product'), ('name', ea['name'])])
    p['description'] = description
    if cover:
        p['image'] = SITE_URL + '/' + cover
    p['url'] = page_url(prefix(lang) + 'ea/%s/' % ea['slug'])
    p['brand'] = collections.OrderedDict([('@type', 'Brand'),
                                          ('name', SITE['brand']['name'])])
    p['sameAs'] = ea['url']
    return ld_script(collections.OrderedDict([('@context', 'https://schema.org'),
                                              ('@graph', [p])]))


def ea_cover(ea):
    """The approved cover image for a product, or None. Only artwork that has been
    approved counts: a product without one ships with no image at all, never with
    the catalogue plate or a placeholder."""
    slug = ea['slug']
    plat = ea['platform'].lower()
    candidates = ['assets/img/cover/%s.webp' % slug]
    for rel_path in candidates:
        if os.path.exists(os.path.join(ROOT, 'docs', rel_path)):
            return rel_path
    return None


def review_proof(lang, slug):
    """The rating and a couple of buyer lines, small, right under the description.
    Nothing is invented: if the harvested data has no entry for this product, the
    page carries no proof block at all."""
    r = EAS_REVIEWS.get(slug)
    if not r:
        return ''
    bits = []
    if r.get('rating'):
        bits.append('<span class="ea-rating">★ %s</span>' % esc(str(r['rating'])))
    if r.get('count'):
        bits.append('<span class="ea-rcount">%s</span>' % esc(
            {'en': '%s reviews on MQL5' % r['count'], 'ar': '%s تقييمًا على MQL5' % r['count']}[lang]))
    quotes = r.get('quotes') or []
    q_html = ''.join('<q>%s</q>' % esc(q) for q in quotes[:2])
    if not bits and not q_html:
        return ''
    return '<p class="ea-proof">' + ' '.join(bits) + (q_html and '<span class="ea-quotes">' + q_html + '</span>' or '') + '</p>'


# ---------------------------------------------------------------- EA facts
# Everything here comes from the product's own MQL5 page: the "recommended
# trading setup" block for symbols, timeframe and the minimum the author asks
# for, the page's platform line, and whether the description explains its
# inputs. A fact the page does not state is not rendered at all: no row, no
# guess, no filler.
EA_FACTS = json.load(open(os.path.join(ROOT, 'data/ea-facts.json'), encoding='utf-8'))
# A warning in his own words for a product whose risk he wants stated before
# anyone decides. Keyed by slug, one entry per language; nothing is printed for
# a product that has no entry.
try:
    EA_NOTES = json.load(open(os.path.join(ROOT, 'data/ea-notes.json'), encoding='utf-8'))
except Exception:
    EA_NOTES = {}

# One label set for every product page. The same fact was being called five
# different things across the 35 pages, which reads as five different facts.
# The money row is called what his own MQL5 listings call it.
FACT_LABELS = {
    'platform': ('Platform', 'المنصة'),
    'symbols': ('Symbols', 'الرموز'),
    'timeframe': ('Timeframe', 'الإطار الزمني'),
    'deposit': ('Minimum deposit', 'أدنى إيداع'),
}
# His own word for the deposit figure, stored per product in data/ea-facts.json
# as deposit_label. A listing that says "suggested starting capital" must not
# reach the page as "minimum deposit", because that turns a reference amount
# into a requirement he never made. A product with no label, or one not listed
# here, falls back to the plain words above.
DEPOSIT_LABELS = {
    'Minimum deposit': ('Minimum deposit', 'أدنى إيداع'),
    'Minimum balance': ('Minimum balance', 'أدنى رصيد'),
    'Starting capital': ('Starting capital', 'رأس مال البداية'),
    'Minimum capital': ('Minimum capital', 'أدنى رأس مال'),
    'Suggested starting capital': ('Suggested starting capital', 'رأس مال بداية مقترح'),
    'Suggested minimum capital': ('Suggested minimum capital', 'أدنى رأس مال مقترح'),
    'Account balance': ('Account balance', 'رصيد الحساب'),
}


# Two pairs of products describe almost the same method. Nothing is merged: the
# note points at the sibling so a reader comparing the two finds the other one,
# and the MQL5 pages stay the authority.
NEAR_TWINS = {
    'arman-flying-different': 'arman-flying-ea-x3',
    'arman-flying-ea-x3': 'arman-flying-different',
    'forex-safety': 'forex-safety-ea2',
    'forex-safety-ea2': 'forex-safety',
}


def ea_facts_html(lang, depth, ea, platform_row=True):
    """A fact row holds a value, never a sentence, and it is written in the
    page's language. The short forms live in data/ea-facts.json under "display",
    one per language; a fact with no short form gets no row at all. The platform
    row is dropped where the page already shows the platform as a tag above the
    name: the same word twice on one screen is one word too many."""
    f = EA_FACTS.get(ea['slug']) or {}
    disp = f.get('display') or {}
    rows = []
    if platform_row:
        rows.append((FACT_LABELS['platform'][0 if lang == 'en' else 1],
                     f.get('platform') or ea['platform']))
    for key in ('symbols', 'timeframe', 'deposit'):
        value = (disp.get(key) or {}).get(lang)
        if value:
            label = FACT_LABELS[key]
            if key == 'deposit':
                label = DEPOSIT_LABELS.get(f.get('deposit_label') or '', label)
            rows.append((label[0 if lang == 'en' else 1], value))
    cells = []
    for label, value in rows:
        v = esc(value)
        # a value that is all Latin is isolated so it cannot drag the line
        # around; a value with Arabic in it is left to the page's own direction
        if lang == 'ar' and not re.search(r'[\u0600-\u06FF]', value):
            v = '<bdi dir="ltr">%s</bdi>' % v
        elif lang == 'ar':
            # a mixed value ("$1,000 فأكثر") keeps its amount in one piece: left
            # to the page direction, "1,000" is split around the comma and reads
            # as 000,1
            v = re.sub(r'(\$?\d[\d,.]*)', r'<bdi dir="ltr">\1</bdi>', v)
        cells.append((label, v))
    # a fact with no value gets no row, and a product with no facts at all says
    # so in one line instead of going silent: an absent row reads as an
    # oversight, a sentence reads as a decision
    if not rows:
        return ('<p class="ea-spec-note">%s</p>'
                % esc({'en': 'My MQL5 listing gives no symbol, timeframe or minimum deposit for this one, so there is no row to show here.',
                       'ar': 'لا يذكر وصفي على MQL5 رمزًا ولا إطارًا زمنيًا ولا حدًا أدنى للإيداع لهذا المستشار، فلا يوجد صف أعرضه هنا.'}[lang]))
    out = '<dl class="ea-spec">' + ''.join(
        '<div><dt>%s</dt><dd>%s</dd></div>' % (esc(k), v) for k, v in cells) + '</dl>'
    twin = NEAR_TWINS.get(ea['slug'])
    if twin:
        other = next((e for e in EAS if e['slug'] == twin), None)
        if other:
            out += ('<p class="ea-twin">%s <a href="%s">%s</a></p>' % (
                esc({'en': 'Close to another product here:', 'ar': 'قريب من منتج آخر هنا:'}[lang]),
                href(lang, 'ea/%s/' % twin, depth), esc(other['name'])))
    return out

def ea_settings_html(lang, ea):
    """The settings table: his own words from the MQL5 description, one row per
    input, grouped where he grouped them. No row is added, reworded or invented;
    a product without that section gets no table. The copy is English, so on the
    Arabic page the table is set left-to-right and says so."""
    if ea['slug'] not in FINISHED:
        return ''
    got = SETTINGS.get(ea['slug'])
    if not got:
        return ('<p class="ea-settings-note">%s</p>'
                % esc({'en': 'My MQL5 listing publishes no list of inputs for this expert, so there is no table here to copy. The description above is my own account of what the settings do.',
                       'ar': 'لا ينشر وصفي على MQL5 قائمة بمدخلات هذا المستشار، فلا يوجد جدول هنا. الشرح أعلاه كلامي أنا عن عمل الإعدادات.'}[lang]))
    if got.get('kind') == 'recommended':
        return ea_recommended_html(lang, got)
    head = {'en': 'Settings', 'ar': 'الإعدادات'}[lang]
    col_k = {'en': 'Input', 'ar': 'الإعداد'}[lang]
    col_v = {'en': 'What it does', 'ar': 'ما يفعله'}[lang]
    ar_rows = SETTINGS_AR.get(ea['slug'], {}) if lang == 'ar' else {}
    rows = []
    last_group = None
    for r in got['rows']:
        g = (r.get('group') or '').strip()
        if g and g != last_group:
            rows.append('<tr class="grp"><th colspan="2">%s</th></tr>' % esc(ar_heading(g, lang, g)))
            last_group = g
        elif not g:
            last_group = None
        # the input name is never touched: same spelling, case and brackets as
        # MQL5, isolated left-to-right inside an Arabic page
        name = esc(r['name'])
        if lang == 'ar':
            name = '<bdi dir="ltr">%s</bdi>' % name
        # his copy keeps its own line breaks, and one cell must keep them too
        own = ar_rows.get(r['name'])
        text = esc(own or r['desc']).replace('\n', '<br>')
        if lang == 'ar' and not own:
            # no Arabic for this row, so the cell is his English sentence: set
            # it left to right inside the Arabic table instead of letting the
            # page direction break it up
            text = '<span dir="ltr">%s</span>' % text
        rows.append('<tr><td class="k">%s</td><td>%s</td></tr>' % (name, text))
    note = ''
    lead = got.get('lead')
    if lead:
        note = '<p class="ea-settings-note">%s</p>' % esc(t(lead, lang))
    return ('<section class="ea-settings">'
            '<h2 class="ea-settings-h">%s</h2>%s'
            '<div class="ea-settings-scroll"><table class="ea-settings-t"%s>'
            '<thead><tr><th>%s</th><th>%s</th></tr></thead><tbody>%s</tbody>'
            '</table></div></section>'
            % (esc(head), note, '', esc(col_k), esc(col_v),
               ''.join(rows)))


def ea_recommended_html(lang, got):
    """A product whose MQL5 page publishes no input list, only a block of
    recommended values. Two columns, his labels and values exactly as printed -
    no unit is converted and no missing value is filled in - under a heading that
    says what it is, so nobody reads it as a full input reference."""
    head = {'en': 'Recommended settings', 'ar': 'الإعدادات الموصى بها'}[lang]
    lead = {'en': 'The values I recommend for a first test, exactly as published on MQL5. A starting configuration, not a full list of the EA inputs.',
            'ar': 'القيم التي أوصي بها لأول اختبار، كما هي منشورة على MQL5. إعدادات بداية، وليست قائمة كاملة بمدخلات المستشار.'}[lang]
    col_k = {'en': 'Setting', 'ar': 'الإعداد'}[lang]
    col_v = {'en': 'Recommended value', 'ar': 'القيمة الموصى بها'}[lang]
    rows = []
    for r in got['rows']:
        name = esc(r['name'])
        val = esc(r['value'])
        if lang == 'ar':
            name = '<bdi dir="ltr">%s</bdi>' % name
            val = '<bdi dir="ltr">%s</bdi>' % val
        rows.append('<tr><td class="k">%s</td><td>%s</td></tr>' % (name, val))
    return ('<section class="ea-settings">'
            '<h2 class="ea-settings-h">%s</h2>'
            '<p class="ea-settings-note">%s</p>'
            '<div class="ea-settings-scroll"><table class="ea-settings-t">'
            '<thead><tr><th>%s</th><th>%s</th></tr></thead><tbody>%s</tbody>'
            '</table></div></section>'
            % (esc(head), esc(lead), esc(col_k), esc(col_v), ''.join(rows)))


def ea_note_html(lang, slug):
    """His own warning, where the decision is made: directly under the buy
    button, before the video and the settings. The words are his, kept exactly;
    this function only places them."""
    note = (EA_NOTES.get(slug) or {}).get(lang)
    if not note:
        return ''
    return '<p class="ea-note">%s</p>' % esc(note)


def ea_cta_html(lang, url):
    """How to buy it, on the first screen: one button and one line that says
    where the money, the licence and the reviews actually live. No price here:
    the price is on MQL5 and changes there. Nothing is promised beside the
    button: the trial offer was withdrawn on 28 December and its line is gone
    from every page."""
    label = {'en': 'Buy on MQL5', 'ar': 'اشتري من MQL5'}[lang]
    note = {'en': 'Opens my product page on the MQL5 Market, where you pay, the licence is issued and the reviews are.',
            'ar': 'يفتح صفحة المنتج الخاصة بي على سوق MQL5: الدفع هناك، والرخصة تُصدر هناك، والتقييمات هناك.'}[lang]
    return ('<p class="ea-cta"><a class="btn" href="%s" target="_blank" rel="noopener noreferrer">'
            '%s <span class="arw" aria-hidden="true">→</span></a></p><p class="ea-cta-note">%s</p>'
            % (url, esc(label), esc(note)))


def ea_buy_panel_html(lang, url):
    """The same way to buy, repeated at the foot of the page for the reader who
    scrolled the whole thing and is now ready."""
    label = {'en': 'Buy on MQL5', 'ar': 'اشتري من MQL5'}[lang]
    line = {'en': 'One product, one page: the sale, the licence and the reviews are handled there.',
            'ar': 'منتج واحد وصفحة واحدة: البيع والرخصة والتقييمات كلها هناك.'}[lang]
    return ('<div class="ea-buy"><p>%s</p><a class="btn" href="%s" target="_blank" '
            'rel="noopener noreferrer">%s <span class="arw" aria-hidden="true">→</span></a></div>'
            % (esc(line), url, esc(label)))


def build_ea_v4(lang, depth, ea):
    """Four things and nothing else: cover, short description, the MQL5 link, the video."""
    _wire_tpl()
    lab = nav_labels(lang)
    slug = ea['slug']
    name = ea['name']
    url = esc(ea['url'])
    # the one-line answer a stranger needs, then the paragraph that explains it
    blurb = t({'en': ea['blurb_en'], 'ar': ea['blurb_ar']}, lang)
    detail = EAS_SHORT.get(slug, {}).get(lang) or blurb
    text = detail
    page_title = name + ' — ' + SITE['brand']['name']
    if lang == 'ar':
        page_title = name + ' — مستشار ميتاتريدر من ' + SITE['brand']['name']

    cover = ea_cover(ea)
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

    owner = {'en': 'I built this expert. It is my own listing on the MQL5 Market, where you pay and where buyers leave the reviews.',
             'ar': 'أنا بنيت هذا المستشار، وهذه صفحة المنتج الخاصة بي على سوق MQL5: الدفع هناك، والتقييمات يكتبها من اشتراه.'}[lang]
    vid = VIDEOS.get(slug) or FINISHED.get(slug, {}).get('video')
    video_html = ''
    if vid:
        play = {'en': 'Play the video', 'ar': 'شغّل الفيديو'}[lang]
        watch = {'en': 'Watch it on YouTube', 'ar': 'شاهده على يوتيوب'}[lang]
        local = FINISHED.get(slug, {}).get('poster')
        if local:
            # his videos are shot upright, so the poster is the thumbnail on a
            # black field at 16:9, served from here: the page then asks no
            # third party for it and the frame cannot come back grey
            poster = asset(local, depth)
            img_html = ('    <img src="%s" alt="" width="1280" height="720" loading="lazy" '
                        'decoding="async">\n' % poster)
            poster_fallback = ''
        else:
            poster = 'https://i.ytimg.com/vi/%s/maxresdefault.jpg' % vid
            poster_fallback = 'https://i.ytimg.com/vi/%s/hqdefault.jpg' % vid
            img_html = ('    <img src="%s" alt="" width="1280" height="720" loading="lazy" '
                        'decoding="async" onerror="this.onerror=null;this.src=\'%s\'">\n'
                        % (poster, poster_fallback))
        credit = ('<p class="ea-video-credit">%s</p>\n'
                  % esc({'en': 'My own recording of this expert.',
                         'ar': 'تسجيلي أنا لهذا المستشار.'}[lang]))
        video_html = ('<div class="ea-video">\n  <button class="video-facade" type="button" '
                      'data-video="%s" aria-label="%s: %s">\n'
                      '%s'
                      '    <span class="video-shade" aria-hidden="true"></span>\n'
                      '    <span class="video-title">%s</span>\n'
                      '    <span class="video-play" aria-hidden="true"></span>\n'
                      '    <span class="video-label">%s</span>\n  </button>\n'
                      '  <p class="ea-video-alt"><a href="https://www.youtube.com/watch?v=%s" '
                      'target="_blank" rel="noopener noreferrer">%s →</a></p>\n'
                      '%s</div>'
                      % (vid, esc(play), esc(name), img_html, esc(name), esc(play), vid, esc(watch),
                         credit))

    if not video_html:
        # no recording exists for this one. Say so in one line: a gap where a
        # player should be reads as a broken page, and a placeholder is a lie.
        video_html = ('<p class="ea-video-none">%s</p>'
                      % esc({'en': 'No recording of this one yet.',
                             'ar': 'لا يوجد تسجيل لهذا المستشار بعد.'}[lang]))

    return (head(lang, depth, page_title, text, 'page-ea-one',
                 path=prefix(lang) + 'ea/%s/index.html' % slug,
                 ld=ld_crumb([(SITE['brand']['name'], page_url(prefix(lang))),
                              (lab['eas'], page_url(prefix(lang) + 'ea/')), (name, None)])
                    + ld_product(lang, ea, meta_description(lang, prefix(lang) + 'ea/%s/index.html' % slug, text)))
            + tpl.header(lang, depth, 'eas', 'ea/%s/index.html' % slug, lab)
            + '<main>' + SPRITE + '<div class="wrap ea-one">'
            + tpl.crumb(lang, depth, [(lab['eas'], href(lang, 'ea/', depth)), (name, None)])
            # The first screen answers three questions before the picture is
            # allowed to take it: what this does (one line), what it trades and
            # on what timeframe (the fact row), and how to buy it (the button).
            + '<div class="ea-hero">'
            + '<div class="ea-hero-body">'
            + tag_html
            + '<h1 class="ea-h1">' + esc(name) + '</h1>'
            + '<p class="ea-lede">' + esc(blurb) + '</p>'
            + '<p class="ea-owner">' + esc(owner) + '</p>'
            + ea_facts_html(lang, depth, ea, platform_row=not tag_html)
            + ea_cta_html(lang, url)
            + ea_note_html(lang, slug)
            + '</div>'
            + '<div class="ea-hero-art">' + cover_html + '</div>'
            + '</div>'
            + ('' if detail == blurb else '<p class="ea-desc">' + esc(detail) + '</p>')
            # the video comes before the input reference: a stranger should meet
            # the recording, not fourteen parameter rows
            + video_html
            + ea_settings_html(lang, ea)
            + ea_buy_panel_html(lang, url)
            + '<p class="ea-cta-note">' + ea_risk_html(lang, depth) + '</p>'
            + '</div></main>'
            + tpl.footer(lang, depth, lab)
            + script(lang, depth, 'video.js'))


def build_strategies_v2(lang, depth):
    """The tree: the families the advisors fall into, the strategies written so
    far under their family, and the advisors that trade each one.

    Nothing is invented. A family with no strategy page says so and lists its
    advisors; it does not get a page of my invention, and it does not pretend a
    strategy is coming. No promise of a video on every page, and no closing
    funnel: the sections stand alone and the header is the only connection."""
    _wire_tpl()
    lab = nav_labels(lang)
    title = {'en': 'Strategies, one by one.', 'ar': 'الاستراتيجيات، واحدة واحدة.'}[lang]
    lede = {'en': 'The tree: the families my expert advisors fall into, the strategies written so far under each one, and the advisors that trade it. Each strategy has a page of its own that says how it works and where it breaks.',
            'ar': 'الشجرة: العائلات التي تنقسم إليها مستشاراتي، والاستراتيجيات المكتوبة حتى الآن تحت كل عائلة، والمستشارات التي تتداولها. ولكل استراتيجية صفحة مستقلة تقول كيف تعمل وأين تنكسر.'}[lang]
    by_slug = {e['slug']: e for e in EAS}
    def ea_links(slugs):
        out = []
        for sl in slugs:
            e = by_slug.get(sl)
            if not e:
                continue
            out.append('<a href="%s">%s</a>' % (href(lang, 'ea/%s/' % sl, depth), esc(e['name'])))
        return ' · '.join(out)
    blocks = []
    for fam_key in FAMILY_ORDER:
        fam = SITE['families'][fam_key]
        fam_eas = [e for e in EAS if e['family'] == fam_key]
        if not fam_eas:
            continue
        strats = [st for st in STRATS if st.get('family') == fam_key]
        inner = ''
        for st in strats:
            poster = 'assets/img/plates/%s.webp' % (st.get('eas') or [''])[0]
            inner += ('<a class="row row-wide" href="%s"><span class="row-plate"><img src="%s" width="120" height="120" alt="" loading="lazy"></span>'
                      '<span class="row-body"><span class="row-top"><span class="row-name">%s</span>'
                      '<span class="row-meta">%s</span></span><span class="row-line">%s</span></span></a>'
                      % (href(lang, 'strategies/' + st['slug'] + '/', depth), asset(poster, depth),
                         esc(t(st['title'], lang)),
                         ('%d min' % _rm(st, lang)) if lang == 'en' else ('%d دقائق' % _rm(st, lang)),
                         esc(t(st.get('line') or st['summary'], lang))))
        if strats:
            # Every advisor in the family, not only the ones attached to a
            # written strategy: a family page lists its own advisors, and a
            # family with twelve must not read as if it had four.
            inner += '<p class="tree-eas">%s %s</p>' % (
                {'en': 'The advisors in this family:', 'ar': 'المستشارات في هذه العائلة:'}[lang],
                ea_links([e['slug'] for e in fam_eas]))
        else:
            inner += '<p class="tree-eas">%s %s</p>' % (
                {'en': 'No strategy page is written for this family yet. The advisors are:',
                 'ar': 'لا توجد صفحة استراتيجية لهذه العائلة بعد. أما المستشارات فهي:'}[lang],
                ea_links([e['slug'] for e in fam_eas]))
        blocks.append('<section class="section tree-fam"><div class="section-head"><h2 class="h2">%s</h2>'
                      '<p class="section-note">%s</p></div><div class="index">%s</div></section>'
                      % (esc(t(fam['name'], lang)), esc(t(fam['note'], lang)), inner))
    meta = (tpl.meta_item(str(len(STRATS)), {'en': 'strategies', 'ar': 'استراتيجية'}[lang])
            + tpl.meta_item(str(len(FAMILY_ORDER)), {'en': 'families', 'ar': 'عائلات'}[lang], last=True))
    return (head(lang, depth, title + ' — ' + SITE['brand']['name'], lede, 'page-strategies', 'index',
                 path=prefix(lang) + 'strategies/index.html',
                 ld=ld_crumb([(SITE['brand']['name'], page_url(prefix(lang))), (lab['strategies'], None)]))
            + tpl.header(lang, depth, 'strategies', 'strategies/index.html', lab)
            + '<main>' + SPRITE + '<div class="wrap">'
            + tpl.article_head(lang, depth, [(lab['strategies'], None)], title, lede, meta)
            + ''.join(blocks)
            + '</div></main>' + tpl.footer(lang, depth, lab))


def build_request_v2(lang, depth):
    _wire_tpl()
    lab = nav_labels(lang)
    c = SITE['contact']
    title = {'en': 'Send me the EA.', 'ar': 'أرسل لي المستشار.'}[lang]
    lede = {'en': 'Pick the kind of work. Telegram opens with the message already written and you can edit it before you send. There is no form here and nothing is stored: what you see in the box is exactly what arrives to me.',
            'ar': 'اختر نوع العمل. يفتح تيليجرام والرسالة مكتوبة، ويمكنك تعديلها قبل أن ترسل. لا يوجد نموذج هنا ولا يُخزَّن شيء: ما تراه في الصندوق هو بالضبط ما يصلني.'}[lang]
    rows = ''
    for o in REQUEST_OPTIONS:
        msg = t(o['msg'], lang)
        rows += ('<h3 id="%s">%s</h3><p>%s</p><pre class="msg">%s</pre>'
                 '<p><a href="%s" rel="noopener" target="_blank">%s %s</a></p>'
                 % (esc(o['anchor']), esc(t(o['title'], lang)), esc(t(o['body'], lang)), esc(msg),
                    esc(tg_link(msg)),
                    {'en': 'Open Telegram with this message', 'ar': 'افتح تيليجرام بهذه الرسالة'}[lang],
                    {'en': '→', 'ar': '←'}[lang]))
    tg = ''.join('<p><a href="%s" rel="noopener" target="_blank">%s</a> — %s</p>'
                 % (esc(i['url']), esc(t(i['label'], lang)), esc(t(i['note'], lang))) for i in c['tg'])
    pay = ' · '.join(c['pay_methods'])
    return (head(lang, depth, title + ' — ' + SITE['brand']['name'], lede, 'page-request', 'index',
                 path=prefix(lang) + 'request/index.html',
                 ld=ld_crumb([(SITE['brand']['name'], page_url(prefix(lang))), (lab['request'], None)]))
            + tpl.header(lang, depth, 'request', 'request/index.html', lab)
            + '<main>' + SPRITE + '<div class="wrap">'
            + tpl.article_head(lang, depth, [(lab['request'], None)], title, lede,
                               tpl.meta_item(str(len(REQUEST_OPTIONS)), {'en': 'ways in', 'ar': 'طرق للإرسال'}[lang], last=True))
            + '<section class="section"><div class="req-body">' + rows + '</div></section>'
            + '<section class="section">' + tpl.head_block(t(c['tg_title'], lang), t(c['tg_title'], lang), t(c['tg_lede'], lang))
            + '<div class="req-body"><p>' + {'en': 'Two ways in: Telegram below, or email to ', 'ar': 'طريقتان للإرسال: تيليجرام أدناه، أو بريد إلى '}[lang]
            + '<a href="mailto:' + SITE['links']['email'] + '">' + SITE['links']['email'] + '</a>' + {'en': '.', 'ar': '.'}[lang] + '</p>' + tg + '</div></section>'
            + '<section class="section">' + tpl.head_block(t(c['pay_title'], lang), t(c['pay_title'], lang), t(c['pay_lede'], lang))
            + '<div class="req-body"><p>' + esc(pay) + '</p></div></section>'
            + '</div></main>' + tpl.footer(lang, depth, lab))


# The text of two home-page sections, lifted verbatim so the standalone pages
# say exactly what the home page says. Written once, in the home page, and read
# here instead of being typed a second time.
try:
    PAGE_SECTIONS = _localize(json.load(open(os.path.join(ROOT, 'data/page-sections.json'), encoding='utf-8')))
except FileNotFoundError:
    PAGE_SECTIONS = {}

WORK_KINDS = [
    ('new-ea',
     {'en': 'A new expert advisor, indicator or script',
      'ar': 'مستشار أو مؤشر أو سكربت جديد'},
     {'en': 'Written in MQL4 or MQL5 from your specification. You receive the source code, so the file is yours.',
      'ar': 'مكتوب بـ MQL4 أو MQL5 من مواصفاتك. تستلم الكود المصدري، فالملف النهائي ملكك.'},
     {'en': 'What I need to start: what it should do, what it should do instead when it should not trade, and the symbol and timeframe you have in mind.',
      'ar': 'ما أحتاجه للبدء: ما يجب أن يفعله، وما يجب أن يفعله بدلًا من ذلك حين لا يجب أن يتداول، والرمز والإطار الزمني اللذان تفكر فيهما.'}),
    ('fix',
     {'en': 'A change, a fix or an addition',
      'ar': 'تعديل أو إصلاح أو إضافة'},
     {'en': 'Something in your file does not work, or you want break-even, a trailing stop, a time filter, lot rules or one more entry condition added.',
      'ar': 'شيء في ملفك لا يعمل، أو تريد إضافة نقطة التعادل أو التريلينغ ستوب أو فلتر وقت أو قواعد لحجم اللوت أو شرط دخول إضافي.'},
     {'en': 'What I need to start: your source file, .mq4 or .mq5. I do not work on a compiled EX4 or EX5.',
      'ar': 'ما أحتاجه للبدء: ملفك المصدري، mq4 أو mq5. أنا لا أعمل على ملف مُجمَّع بصيغة EX4 أو EX5.'}),
    ('conversion',
     {'en': 'A conversion between MQL4 and MQL5',
      'ar': 'تحويل بين MQL4 و MQL5'},
     {'en': 'In either direction, from your source file, with the whole thing carried across: orders, position management, trailing, sessions, spread handling and magic numbers.',
      'ar': 'في أي اتجاه، من ملفك المصدري، وينتقل كل شيء: الأوامر، وإدارة الصفقات، والتريلينغ، والجلسات، والتعامل مع السبريد، وأرقام الماجيك.'},
     {'en': 'What I need to start: the source file you have, and which platform you are moving to.',
      'ar': 'ما أحتاجه للبدء: الملف المصدري الذي لديك، والمنصة التي تنتقل إليها.'}),
]


def build_work_index(lang, depth):
    """The Work page: the three kinds of work, each pointing at its own page.
    No price is printed here - the prices on the home page are the ones in
    question, and a second copy of them would be a second place to be wrong."""
    _wire_tpl()
    lab = nav_labels(lang)
    title = {'en': 'Work', 'ar': 'العمل'}[lang]
    lede = {'en': 'Three kinds of work on MetaTrader code, each with a page of its own. I read the file or the specification first, then quote a price and a date. Nothing starts before you agree to both.',
            'ar': 'ثلاثة أنواع من العمل على كود ميتاتريدر، ولكل نوع صفحته. أقرأ الملف أو المواصفات أولًا، ثم أخبرك بالسعر والموعد. ولا شيء يبدأ قبل أن توافق على الاثنين.'}[lang]
    blocks = ''
    for key, h, what, need in WORK_KINDS:
        blocks += ('<h3><a href="%s">%s</a></h3><p>%s</p><p>%s</p>'
                   % (href(lang, 'work/%s/' % key, depth), esc(h[lang]),
                      esc(what[lang]), esc(need[lang])))
    note = {'en': 'The fourth thing I do, writing a product listing and its five images, needs no source file. It is described on the home page with the rest of the prices, and it starts the same way: send the product and I reply with a price.',
            'ar': 'الشيء الرابع الذي أعمله، كتابة إعلان منتج وصوره الخمس، لا يحتاج ملفًا مصدريًا. وهو موصوف في الرئيسية مع بقية الأسعار، ويبدأ بالطريقة نفسها: أرسل المنتج وأجيبك بالسعر.'}[lang]
    cta = {'en': 'Send me the file or the specification, and I reply within one working day with a price and a date.',
           'ar': 'أرسل لي الملف أو المواصفات، وأجيب خلال يوم عمل واحد بالسعر والموعد.'}[lang]
    return (head(lang, depth, title + ' — ' + SITE['brand']['name'], lede, 'page-work', 'index',
                 path=prefix(lang) + 'work/index.html',
                 ld=ld_crumb([(SITE['brand']['name'], page_url(prefix(lang))), (title, None)]))
            + tpl.header(lang, depth, 'work', 'work/index.html', lab)
            + '<main>' + SPRITE + '<div class="wrap">'
            + tpl.article_head(lang, depth, [(title, None)], title, lede,
                               tpl.meta_item('3', {'en': 'kinds of work', 'ar': 'أنواع من العمل'}[lang], last=True))
            + '<section class="section"><div class="req-body">' + blocks + '<p>' + esc(note) + '</p></div></section>'
            + '<section class="section"><div class="req-body"><p>' + esc(cta) + '</p>'
            + '<p><a class="btn" href="' + href(lang, 'request/', depth) + '">'
            + {'en': 'Send me the EA', 'ar': 'أرسل لي المستشار'}[lang] + '</a></p></div></section>'
            + '</div></main>' + tpl.footer(lang, depth, lab))


# The closing block at the foot of the two section pages: one sentence and one
# button, written 23 December in his own vocabulary, pointing at the request
# page where the Telegram message is already drafted. Word for word as approved;
# the audit's complaint was that both pages ended with no way to the door.
CLOSING_BLOCK = {
    'text': {
        'en': 'Already have an EA that needs a fix, a change or an addition? Send me the source file with what you want different, and I will answer within one working day with a price and a date.',
        'ar': 'عندك مستشار يحتاج إصلاحًا أو تعديلًا أو إضافة؟ أرسل لي الملف المصدري وما تريد تغييره، وأجيبك خلال يوم عمل واحد بالسعر والموعد.'},
    'button': {'en': 'Send me the EA', 'ar': 'أرسل لي المستشار'},
}


def build_section_page(lang, depth, key):
    """A home-page section given a page of its own: How it works, and Questions.
    The text is the home page's own, lifted verbatim."""
    _wire_tpl()
    lab = nav_labels(lang)
    titles = {'how': {'en': 'How it works', 'ar': 'كيف يعمل'},
              'questions': {'en': 'Questions', 'ar': 'أسئلة'}}
    ledes = {'how': {'en': 'Four steps, no account and no cart. Nothing starts before you agree to the price and the date.',
                     'ar': 'أربع خطوات، بلا حساب وبلا سلة شراء. ولا شيء يبدأ قبل أن توافق على السعر والموعد.'},
             'questions': {'en': 'What people ask before they send a file, answered plainly.',
                           'ar': 'ما يسأله الناس قبل أن يرسلوا ملفًا، بإجابة صريحة.'}}
    body = PAGE_SECTIONS.get(lang, {}).get(key, '')
    if not body:
        return None
    # The home page's section opens with its own eyebrow and heading; the page
    # already has an H1 and a standfirst above this, so that block is dropped
    # rather than printed a second time.
    cut = body.find('<ol class="steps">') if key == 'how' else body.find('<div class="prose">')
    if cut > 0:
        body = body[cut:]
    title = titles[key][lang]
    lede = ledes[key][lang]
    page = '%s/index.html' % key
    crumb = [(SITE['brand']['name'], page_url(prefix(lang))), (title, None)]
    if key == 'questions':
        # This page prints a stored copy of the home page's section, and the two
        # can differ by a row. The FAQ markup is read out of that copy, so it
        # always lists exactly the answers this page shows.
        ld = ld_crumb_with_faq(crumb, lang, [(html.unescape(re.sub(r'<[^>]+>', '', a)),
                                              html.unescape(re.sub(r'<[^>]+>', '', b))) for a, b
                                             in re.findall(r'<h3>(.*?)</h3>\s*<p>(.*?)</p>', body, re.S)])
    else:
        ld = ld_crumb(crumb)
    return (head(lang, depth, title + ' — ' + SITE['brand']['name'], lede, 'page-' + key, 'index',
                 path=prefix(lang) + page,
                 ld=ld)
            + tpl.header(lang, depth, key, page, lab)
            + '<main>' + SPRITE + '<div class="wrap">'
            + tpl.article_head(lang, depth, [(title, None)], title, lede,
                               tpl.meta_item(SITE['brand']['name'], '', last=True))
            + '<section class="section">' + body + '</section>'
            + ('<div class="cta"><p>%s</p><a class="btn" href="%s">%s '
               '<span class="ar" aria-hidden="true"><svg width="16" height="16">'
               '<use href="#i-arrow-right"/></svg></span></a></div>'
               % (esc(CLOSING_BLOCK['text'][lang]), href(lang, 'request/', depth),
                  esc(CLOSING_BLOCK['button'][lang])))
            + '</div></main>' + tpl.footer(lang, depth, lab))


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


def broker_block(lang, depth):
    """The broker section in the shape the old build had it: the wordmark, the
    heading, the four account types as a ticked list, and the button. The one
    addition is the affiliate disclosure, directly under the button: an
    affiliate link without it is a risk to Samir, not to the reader."""
    br = SITE['broker']
    ticks = ''.join('<li>%s</li>' % esc(t(a, lang)) for a in br['accounts'])
    art = ('<figure class="broker-art"><picture>'
           '<source media="(max-width: 760px)" srcset="%s" type="image/webp">'
           '<img src="%s" alt="%s" width="1920" height="1080" loading="lazy" decoding="async">'
           '</picture></figure>'
           % (asset(br['image_small'], depth), asset(br['image'], depth), esc(br['name'])))
    return (tpl.head_block(t(br['eyebrow'], lang), t(br['title'], lang))
            + '<div class="broker-panel">' + art
            + '<div class="broker-copy"><ul class="ticks">' + ticks + '</ul>'
            + '<p class="broker-cta"><a class="btn" href="' + esc(SITE['links']['broker_affiliate'])
            + '" rel="sponsored nofollow noopener" target="_blank">' + esc(t(br['cta'], lang)) + '</a></p>'
            + '<p class="broker-note"><small>' + esc(t(br['disclosure'], lang)) + '</small></p>'
            + '</div></div>')


def build_home_v2(lang, depth):
    _wire_tpl()
    lab = nav_labels(lang)
    h = SITE['hero']
    facts = ''.join('<span>%s</span>%s' % (esc(t(f, lang)), '' if i == len(h['facts']) - 1 else '<span class="dot">|</span>')
                    for i, f in enumerate(h['facts']))
    work_keys = ['new-ea', 'fix', 'conversion', None]
    work = ''.join(
        '<li class="step"><div class="step-no">%02d</div><div>%s<p>%s</p></div></li>'
        % (i + 1,
           ('<h3 class="step-h"><a href="%s">%s</a></h3>' % (href(lang, 'work/%s/' % k, depth), esc(t(w['title'], lang)))
            if k else '<h3 class="step-h">%s</h3>' % esc(t(w['title'], lang))),
           esc(t(w['body'], lang)))
        for i, (w, k) in enumerate(zip(SITE['work']['items'], work_keys)))
    work = '<ol class="steps">' + work + '</ol>'
    how = [(t(s['title'], lang), t(s['body'], lang)) for s in SITE['how']['steps']]
    # two columns: the work with its detail under it, and the price.
    # The third column was leaving the name wrapping to three lines.
    prows = ''
    for r in SITE['prices']['rows']:
        price = t(r['price'], lang)
        note = (' · ' + t(r['note'], lang)) if r.get('note') else ''
        detail = t(r['covers'], lang) + ((' · ' + t(r['note'], lang)) if r.get('note') else '')
        prows += ('<tr><td class="work"><b>%s</b><br><span class="code">%s</span></td><td class="val">%s</td></tr>'
                  % (esc(t(r['work'], lang)), esc(detail), esc(price)))
    table = ('<div class="table-wrap"><table class="spec"><caption>%s</caption>'
             '<thead><tr><th>%s</th><th>%s</th></tr></thead><tbody>%s</tbody></table></div>'
             % (esc(t(SITE['prices']['title'], lang)), esc(t(SITE['prices']['head']['work'], lang)),
                esc(t(SITE['prices']['head']['price'], lang)), prows))
    faq = ''.join('<h3>%s</h3><p>%s</p>' % (esc(t(q['q'], lang)), esc(t(q['a'], lang))) for q in SITE['questions']['items'])
    c = SITE['contact']
    tg = ''.join('<p><a href="%s" rel="noopener" target="_blank">%s</a> — %s</p>'
                 % (esc(i['url']), esc(t(i['label'], lang)), esc(t(i['note'], lang))) for i in c['tg'])
    br = SITE['broker']
    feat, rest = featured_eas()
    picks_head = {'en': 'My expert advisors', 'ar': 'مستشاراتي'}
    picks_lede = {'en': 'Ten I would start with. Every one is sold on the MQL5 Market, and most can be rented by the month before you buy.',
                  'ar': 'عشرة أبدأ بها. كلها تُباع على سوق MQL5، وأكثرها يمكن استئجاره شهريًا قبل الشراء.'}
    rest_head = {'en': 'The rest of my EAs', 'ar': 'بقية مستشاراتي'}
    rest_lede = {'en': 'The other %d, in the catalogue with the filters and the search.' % len(rest),
                 'ar': 'الـ%d الباقية، في الكتالوج مع الفلاتر والبحث.' % len(rest)}
    picks_grid = '<div class="ea-grid">' + ''.join(ea_card(lang, depth, e) for e in feat) + '</div>'
    rest_list = '<div class="ea-more">' + ''.join(ea_card(lang, depth, e, small=True) for e in rest) + '</div>'
    cta = tpl.cta_block({'en': 'The request', 'ar': 'الطلب'}[lang], t(SITE['cta'], lang),
                        {'en': 'Tell me what you need and I answer within one working day with a price and a date.',
                         'ar': 'أخبرني بما تحتاجه وأجيب خلال يوم عمل واحد بالسعر والموعد.'}[lang],
                        t(SITE['cta'], lang), href(lang, 'request/', depth),
                        {'en': 'No form, no upload, and nothing is sent until you send it.',
                         'ar': 'لا نموذج ولا رفع ملفات، ولا يُرسل شيء حتى ترسله أنت.'}[lang])
    # the tour of the site: no claim about what it shows beyond what it is,
    # and nothing to press that carries a promise
    tour_head = {
        'en': ('The site, on video', 'Seven minutes, the whole site.',
               'A tour of the site in one pass, filmed in English.'),
        'ar': ('الموقع بالفيديو', 'سبع دقائق، الموقع كله.',
               'جولة على الموقع في مرة واحدة، مسجّلة بالإنجليزية.'),
    }
    tour_label = {'en': 'Play the tour', 'ar': 'شغّل الجولة'}
    tour_aria = {'en': 'Play the seven-minute tour of the site',
                 'ar': 'شغّل جولة الموقع، سبع دقائق'}
    return (head(lang, depth, SITE['brand']['name'] + ' — ' + t(h['title'], lang), t(h['lede'], lang), 'page-home', 'index',
                 path=prefix(lang) + 'index.html', ld=preload_hero(depth) + ld_home(lang),
                 verify=GOOGLE_VERIFY)
            + tpl.header(lang, depth, 'home', 'index.html', lab)
            + '<main>' + SPRITE
            # the hero is its own full-width band, outside the text column, so its
            # mask can reach the window edge with width:100% and never 100vw
            + '<div class="hero-dark"><div class="wrap">'
            + tpl.article_head(lang, depth, [(SITE['brand']['name'], None)], t(h['title'], lang), t(h['lede'], lang), facts)
            + '<p class="mql5-link"><a href="' + MQL5_SELLER + '" rel="noopener" target="_blank">'
            + {'en': 'See the products on MQL5', 'ar': 'اطّلع على المستشارات على MQL5'}[lang] + ' →</a></p>'
            + '</div></div>'
            + '<div class="wrap">'
            # The tour, right under the hero: a visitor who wants the whole site
            # in one pass meets it before the catalogue rather than after it.
            # Nothing is requested from YouTube until the play button is pressed.
            + '<section class="section home-tour" id="tour">'
            + tpl.head_block(*tour_head[lang])
            + '<div class="tour-video"><button class="video-facade" type="button" data-video="_rO71frGVZE" '
            + 'aria-label="' + esc(tour_aria[lang]) + '">'
            + '<img src="' + asset('assets/img/site-tour-480.webp', depth) + '" '
            + 'srcset="' + asset('assets/img/site-tour-480.webp', depth) + ' 480w, '
            + asset('assets/img/site-tour-720.webp', depth) + ' 720w, '
            + asset('assets/img/site-tour-960.webp', depth) + ' 960w" '
            + 'sizes="(max-width: 760px) 92vw, 760px" width="960" height="540" '
            + 'loading="lazy" decoding="async" alt="">'
            + '<span class="video-shade" aria-hidden="true"></span>'
            + '<span class="video-play" aria-hidden="true"></span>'
            + '<span class="video-label">' + esc(tour_label[lang]) + '</span>'
            + '</button></div></section>'
            + script(lang, depth, 'video.js')
            + '<section class="section" id="work">' + tpl.head_block(t(SITE['work']['eyebrow'], lang), t(SITE['work']['title'], lang), t(SITE['work']['lede'], lang)) + work + '</section>'
            + '<section class="section" id="prices">' + tpl.head_block(t(SITE['prices']['title'], lang), t(SITE['prices']['title'], lang), t(SITE['prices']['lede'], lang)) + table
            # the quote line sits directly under the table: the figures are a
            # starting point, and this is the one sentence that says so
            + '<div class="prose"><p>' + esc(t(SITE['prices']['quote'], lang)) + '</p><p>' + esc(t(SITE['prices']['tiers'], lang)) + '</p><p>' + esc(t(SITE['prices']['terms'], lang)) + '</p></div></section>'
            + '<section class="section" id="eas">' + tpl.head_block(t(picks_head, lang), t(picks_head, lang), t(picks_lede, lang)) + picks_grid + '</section>'
            + '<section class="section" id="more">' + tpl.head_block(t(rest_head, lang), t(rest_head, lang), t(rest_lede, lang)) + rest_list + '</section>'
            + '<section class="section" id="broker">' + broker_block(lang, depth) + '</section>'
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
            + '</div></section>'
            + '</div></main>' + tpl.footer(lang, depth, lab))

if __name__ == '__main__':
    main()
