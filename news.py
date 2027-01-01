#!/usr/bin/env python3
"""The news section: /news/ and /ar/news/.

Data: data/news.json, written by tools/fetch_news.py and refreshed by the news
job in .github/workflows/refresh.yml. The snapshot is baked into the markup, so a
visitor never calls a third party and the page works with the scripts off.

The rule the page keeps: every line is a headline exactly as published, the
body that issued it as plain text, the time, and a link to the original. No
summary, no excerpt, no body text, no image, no translation. What each source
permits is stated at the foot of the page, and the code that fetches them
(tools/fetch_news.py) carries the same list.
"""
import datetime as dt
import json
import os

import build as B

NEWS_JSON = os.path.join(B.ROOT, 'data/news.json')
# Arabic renderings of the official headlines, written by hand and keyed by the
# item id. The Fed, ECB and BLS text is public domain or reusable with
# attribution, so translating it is ours to do; a Global Voices headline is
# somebody's own writing and is never translated here.
NEWS_AR = os.path.join(B.ROOT, 'data/news-ar.json')
OFFICIAL = ('fed', 'ecb')
STALE_MS = 3 * 60 * 60 * 1000          # three hourly refreshes missed

# Who issued it, in each language. The English name is what the body calls
# itself, so it is the same string on both pages.
PUBLISHER = {
    'fed': {'en': 'Federal Reserve Board', 'ar': 'مجلس الاحتياطي الفيدرالي'},
    'ecb': {'en': 'European Central Bank', 'ar': 'البنك المركزي الأوروبي'},
    'gv': {'en': 'Global Voices', 'ar': 'الأصوات العالمية'},
}

T = {
    'en': dict(
        crumb=('Home', 'News'),
        eyebrow='Updated %s',
        h1='The news, as it was published.',
        lede='Federal Reserve and European Central Bank releases, the latest US numbers, and headlines from the world’s press. Every line carries the body that issued it, the time, and a link to the original. Nothing here is summarised, shortened or rewritten.',
        stat_head='headlines',
        stat_src='sources answering',
        stat_at='updated %s',
        banks_k='Central banks',
        banks_h='What the central banks said',
        banks_n='Press releases as the Federal Reserve Board and the European Central Bank published them. Speeches and interviews are not included.',
        nums_k='The numbers',
        nums_h='The latest US figures',
        nums_n='As the Bureau of Labor Statistics published them, with the series ID so you can check the source.',
        world_k='World headlines',
        world_h='From the world’s press',
        world_n='Headline, publication and link. The article stays with the publication that wrote it.',
        other_lang='in Arabic',
        none='Nothing was published by this source in the window the page keeps.',
        failed='%s did not answer at the last refresh, so this section is short.',
        stale='This page was built from a snapshot taken at %s and the feed has not refreshed since, so the headlines below may be behind.',
        times='Times are shown in <b id="tzname">UTC</b>, your device’s zone, not the server’s.',
        month=['January', 'February', 'March', 'April', 'May', 'June', 'July',
               'August', 'September', 'October', 'November', 'December'],
        note=[
            '<b>What is stored, and what is not.</b> The headline exactly as published, the issuing body or publication, the time, and the link. No summary, no excerpt, no body text, no image, and no translation: a translated headline is a modified one, so headlines stay in the language they were written in and are marked when that is not the language of this page.',
            '<b>Federal Reserve Board.</b> Press releases from the Federal Reserve. Information published on the Federal Reserve’s site is in the public domain and may be copied and distributed without permission; it is cited here to the Board of Governors of the Federal Reserve System.',
            '<b>US Bureau of Labor Statistics.</b> Figures from the Bureau of Labor Statistics, which publishes its data in the public domain and asks to be cited as the source: U.S. Bureau of Labor Statistics, <a href="https://www.bls.gov/" rel="noopener" target="_blank">bls.gov</a>.',
            '<b>European Central Bank.</b> Press releases from the ECB, reproduced with attribution. The material is free from the ECB. Headlines are reproduced verbatim and unmodified, and this page does not frame the ECB’s site. Source: European Central Bank, <a href="https://www.ecb.europa.eu/" rel="noopener" target="_blank">ecb.europa.eu</a>.',
            '<b>Global Voices.</b> Headlines from Global Voices in Arabic, published under a Creative Commons Attribution licence and reproduced with attribution to Global Voices and to the author named on each item, linking to the original.',
            '<b>What this page is not.</b> It is not a trading signal and it does not predict what a headline will do to price. A frozen feed never renders as a confident page: if the snapshot stops refreshing, the line at the top of the page says so.',
        ],
    ),
    'ar': dict(
        crumb=('الرئيسية', 'الأخبار'),
        eyebrow='محدَّث %s',
        h1='الأخبار كما نُشرت.',
        lede='بيانات الاحتياطي الفيدرالي والبنك المركزي الأوروبي، وأحدث الأرقام الأمريكية، وعناوين من صحافة العالم. كل سطر يحمل الجهة التي أصدرته، والوقت، ورابط الأصل. لا تلخيص هنا ولا اختصار ولا إعادة كتابة.',
        stat_head='عنوانًا',
        stat_src='مصادر تستجيب',
        stat_at='محدَّث %s',
        banks_k='البنوك المركزية',
        banks_h='ما قالته البنوك المركزية',
        banks_n='البيانات الصحفية كما نشرها مجلس الاحتياطي الفيدرالي والبنك المركزي الأوروبي. الخطابات والمقابلات ليست ضمنها.',
        nums_k='الأرقام',
        nums_h='أحدث الأرقام الأمريكية',
        nums_n='كما نشرها مكتب إحصاءات العمل، مع رمز السلسلة لتتحقق من المصدر.',
        world_k='عناوين من العالم',
        world_h='من صحافة العالم',
        world_n='العنوان والصحيفة والرابط. المقال يبقى عند من كتبه.',
        other_lang='بالإنجليزية',
        none='لم تنشر هذه الجهة شيئًا في المدة التي تحتفظ بها الصفحة.',
        failed='%s لم تستجب عند آخر تحديث، فهذا القسم أقصر من المعتاد.',
        stale='بُنيت هذه الصفحة على نسخة سُحبت في %s ولم تتحدّث التغذية بعدها، فالعناوين أدناه قد تكون متأخرة.',
        times='الأوقات بتوقيت <b id="tzname">UTC</b>، توقيت جهازك، لا توقيت الخادم.',
        month=['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو',
               'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر'],
        note=[
            '<b>ما يُحفظ وما لا يُحفظ.</b> العنوان كما نُشر بالضبط، والجهة أو الصحيفة التي أصدرته، والوقت، والرابط. لا ملخّص ولا مقتطف ولا نص مقال ولا صورة ولا ترجمة: العنوان المترجم عنوان معدَّل، فتبقى العناوين بلغتها التي كُتبت بها، ويُشار إلى لغتها حين تختلف عن لغة الصفحة.',
            '<b>الترجمة.</b> عناوين الاحتياطي الفيدرالي والبنك المركزي الأوروبي مترجمة عندنا إلى العربية، ويبقى العنوان الأصلي ورابطه كما نُشر: اضغط العنوان للوصول إلى الأصل.',
            '<b>مجلس الاحتياطي الفيدرالي.</b> بيانات صحفية من الاحتياطي الفيدرالي. المعلومات المنشورة على موقعه ملك عام، يجوز نسخها وتوزيعها دون إذن، وتُنسب هنا إلى مجلس حكام نظام الاحتياطي الفيدرالي.',
            '<b>مكتب إحصاءات العمل الأمريكي.</b> أرقام من مكتب إحصاءات العمل، الذي ينشر بياناته في الملك العام ويطلب نسبتها إليه: U.S. Bureau of Labor Statistics، <a href="https://www.bls.gov/" rel="noopener" target="_blank">bls.gov</a>.',
            '<b>البنك المركزي الأوروبي.</b> بيانات صحفية من البنك المركزي الأوروبي، منشورة مع نسبة الفضل. المادة مجانية من البنك المركزي الأوروبي. العناوين منقولة حرفيًا دون تعديل، وهذه الصفحة لا تؤطّر موقع البنك. المصدر: European Central Bank، <a href="https://www.ecb.europa.eu/" rel="noopener" target="_blank">ecb.europa.eu</a>.',
            '<b>الأصوات العالمية.</b> عناوين من «الأصوات العالمية» بالعربية، منشورة تحت رخصة المشاع الإبداعي مع نسبة الفضل إلى الأصوات العالمية وإلى كاتب كل مادة، ورابطة بالأصل.',
            '<b>وما ليست هذه الصفحة.</b> ليست إشارة تداول ولا تتنبأ بما سيفعله عنوان بالسعر. والتغذية المتوقفة لا تُعرض صفحة واثقة: إن توقف التحديث، قال السطر في أعلى الصفحة ذلك.',
        ],
    ),
}

JS = """
(function () {
  var loc = '%%LOCALE%%';
  var tz = 'UTC';
  try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || tz; } catch (e) {}
  var el = document.getElementById('tzname');
  if (el) el.textContent = tz;
  function fmt(o) {
    try { o.timeZone = tz; return new Intl.DateTimeFormat(loc, o); } catch (e) { return null; }
  }
  var f = fmt({day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit', hourCycle: 'h23'});
  Array.prototype.forEach.call(document.querySelectorAll('time[data-utc]'), function (t) {
    var d = new Date(t.getAttribute('data-utc'));
    if (isNaN(d) || !f) return;
    t.textContent = f.format(d);
  });
  var stale = document.getElementById('stalewarn');
  if (stale) {
    var at = new Date(stale.getAttribute('data-fetched'));
    if (!isNaN(at) && (Date.now() - at.getTime()) > %%STALE_MS%%) stale.hidden = false;
  }
})();
"""


def _load_ar():
    try:
        with open(NEWS_AR, encoding='utf-8') as fh:
            return json.load(fh).get('items') or {}
    except (FileNotFoundError, ValueError):
        return {}


AR_ITEMS = _load_ar()


def load():
    try:
        with open(NEWS_JSON, encoding='utf-8') as fh:
            return json.load(fh)
    except (FileNotFoundError, ValueError):
        return None


def stamp(model, lang):
    d = dt.datetime.fromisoformat(model['fetched_at'].replace('Z', '+00:00'))
    m = T[lang]['month']
    if lang == 'en':
        return '%d:%02d GMT, %d %s %d' % (d.hour, d.minute, d.day, m[d.month - 1], d.year)
    return '%d:%02d GMT، %d %s %d' % (d.hour, d.minute, d.day, m[d.month - 1], d.year)


def when(iso, lang):
    if not iso:
        return ''
    d = dt.datetime.fromisoformat(iso.replace('Z', '+00:00'))
    m = T[lang]['month']
    return '%d %s · %02d:%02d' % (d.day, m[d.month - 1], d.hour, d.minute)


def row(lang, it):
    """One headline: the body, the time, the headline, the link."""
    src = PUBLISHER.get(it['source'], {}).get(lang) or it['publisher']
    if it['source'] == 'gv' and it.get('author'):
        src = '%s · %s' % (src, it['author'])
    lang_tag = ''
    if it['lang'] != lang:
        lang_tag = '<span class="n-lang">%s</span>' % B.esc(T[lang]['other_lang'])
    head = B.esc(it['headline'])
    if lang == 'ar' and it['source'] in OFFICIAL and it['id'] in AR_ITEMS:
        head = B.esc(AR_ITEMS[it['id']])
        lang_tag = '<span class="n-lang">%s</span>' % B.esc('ترجمة')
    elif it['lang'] != lang:
        head = '<bdi dir="ltr">%s</bdi>' % head
    return (
        '<a class="nrow" href="%s" target="_blank" rel="noopener noreferrer">'
        '<span class="n-meta"><span class="n-src">%s</span>%s'
        '<time data-utc="%s">%s</time></span>'
        '<span class="n-head" lang="%s">%s</span></a>'
        % (B.esc(it['url']), B.esc(src), lang_tag,
           B.esc(it['published_at'] or ''), B.esc(when(it['published_at'], lang)),
           it['lang'], head))


def num_value(s):
    v = s['value']
    if s['unit'] == 'percent':
        return v + '<span class="unit">%</span>'
    if s['unit'] == 'usd':
        return '<span class="unit">$</span>' + v
    return v


def num_period(s, lang):
    m = T[lang]['month']
    if s.get('month'):
        return '%s %s' % (m[s['month'] - 1], s['year'])
    return s['year']


def build_news_page(lang, depth):
    model = load()
    if not model or not model.get('items'):
        return None
    t = T[lang]
    items = model['items']
    banks = [i for i in items if i['source'] in ('fed', 'ecb')]
    world = [i for i in items if i['source'] == 'gv']
    world.sort(key=lambda i: i['published_at'] or '', reverse=True)
    ok_sources = [k for k, v in model['sources'].items() if v.get('ok')]
    stamp_txt = stamp(model, lang)

    stale = ('<p class="stale-note" id="stalewarn" data-fetched="%s" hidden>%s</p>'
             % (B.esc(model['fetched_at']), B.esc(t['stale'] % stamp_txt)))

    stats = ''.join('<li>%s</li>' % B.esc(s) for s in (
        '%d %s' % (len(items), t['stat_head']),
        '%d %s' % (len(ok_sources) + (1 if model.get('bls') else 0), t['stat_src']),
    ))

    def section(kicker, title, note, body, extra=''):
        if not body:
            return ''
        return ('<section class="section"><div class="section-head">'
                '<span class="eyebrow">%s</span><h2>%s</h2></div>'
                '<p class="section-note">%s</p>%s%s</section>'
                % (B.esc(kicker), B.esc(title), B.esc(note), extra, body))

    banks_html = ''.join(row(lang, i) for i in banks)
    if not banks_html:
        banks_html = '<p class="muted">%s</p>' % B.esc(t['none'])

    nums = ''
    if model.get('bls') and model['bls'].get('series'):
        cards = ''.join(
            '<div class="news-num"><p class="news-num-label">%s</p>'
            '<p class="news-num-value">%s</p>'
            '<p class="news-num-meta">%s · <a href="https://data.bls.gov/timeseries/%s" '
            'target="_blank" rel="noopener noreferrer">%s</a></p></div>'
            % (B.esc(s['label_' + lang]), num_value(s), B.esc(num_period(s, lang)),
               B.esc(s['id']), B.esc(s['id']))
            for s in model['bls']['series'])
        nums = '<div class="news-nums">%s</div>' % cards

    world_html = ''.join(row(lang, i) for i in world)
    if not world_html:
        world_html = '<p class="muted">%s</p>' % B.esc(
            t['failed'] % ('Global Voices' if lang == 'en' else 'الأصوات العالمية'))

    notes = ''.join('<p>%s</p>' % p for p in t['note'])
    js = JS.replace('%%LOCALE%%', 'en-GB' if lang == 'en' else 'ar-u-nu-latn') \
           .replace('%%STALE_MS%%', str(STALE_MS))

    title = '%s — %s' % ('News' if lang == 'en' else 'الأخبار',
                         'Samir Arman' if lang == 'en' else 'سمير أرمان')
    path = B.prefix(lang) + 'news/index.html'
    out = B.head(lang, depth, title, t['lede'], page_class='page-news', sheet='catalogue',
                 path=path)
    out += B.header(lang, depth, current='news', page='news/index.html')
    out += (
        '<section class="page-head"><div class="wrap">'
        '<p class="crumbs"><a href="%s">%s</a><span aria-hidden="true">/</span><span>%s</span></p>'
        '<p class="eyebrow">%s</p><h1>%s</h1><p class="lede">%s</p>'
        '<ul class="stats">%s</ul></div></section>'
        '<div class="wrap">%s'
        '%s'
        '<p class="muted news-tz">%s</p>'
        '%s'
        '%s'
        '<div class="foot-note">%s</div>'
        '</div>') % (
            B.href(lang, '', depth), B.esc(t['crumb'][0]), B.esc(t['crumb'][1]),
            B.esc(t['eyebrow'] % stamp_txt), B.esc(t['h1']), B.esc(t['lede']), stats,
            stale,
            section(t['banks_k'], t['banks_h'], t['banks_n'], '<div class="news-list">%s</div>' % banks_html),
            t['times'],
            section(t['nums_k'], t['nums_h'], t['nums_n'], nums),
            section(t['world_k'], t['world_h'], t['world_n'], '<div class="news-list">%s</div>' % world_html),
            notes)
    out += '</main>'
    out += B.footer(lang, depth)
    out += '<script>%s</script>\n</body>\n</html>\n' % js
    return out
