import io, ast, json, os

# a place for the harvested ratings and quotes, empty until the data lands
p = 'data/eas-reviews.json'
if not os.path.exists(p):
    io.open(p, 'w', encoding='utf-8').write('{}\n')
    print('created', p)

p = 'build.py'
s = io.open(p, encoding='utf-8').read()

s = s.replace("EA_SHAPE = 'v2'", "EA_SHAPE = 'v4'")

if 'EAS_REVIEWS' not in s:
    anchor = "EAS_SHORT = json.load(open(os.path.join(ROOT, 'data/eas-short.json'), encoding='utf-8'))"
    assert s.count(anchor) == 1
    s = s.replace(anchor, anchor + "\nEAS_REVIEWS = json.load(open(os.path.join(ROOT, 'data/eas-reviews.json'), encoding='utf-8'))")

old = """            + '<p class="ea-mql5"><a href="' + url + '" target="_blank" rel="noopener noreferrer">'
            + {'en': 'See it on MQL5', 'ar': 'شاهده على MQL5'}[lang] + ' →</a></p>'"""
new = """            + '<p class="ea-mql5"><a href="' + url + '" target="_blank" rel="noopener noreferrer">'
            + {'en': 'See it on MQL5', 'ar': 'شاهده على MQL5'}[lang] + ' →</a></p>'
            + review_proof(lang, slug)"""
assert s.count(old) == 1
s = s.replace(old, new)

if 'def review_proof' not in s:
    anchor = "def build_ea_v4(lang, depth, ea):"
    fn = '''def review_proof(lang, slug):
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


'''
    s = s.replace(anchor, fn + anchor)

io.open(p, 'w', encoding='utf-8').write(s)
ast.parse(s)
print('v4 on, review proof slot added')
