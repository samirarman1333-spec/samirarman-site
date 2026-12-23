import io, ast

p = 'build.py'
s = io.open(p, encoding='utf-8').read()

LEGAL = '''# ---------------------------------------------------------------- legal pages
# Four documents, each one markdown file per language, written by the author and
# filled here. A new document is a new file plus one entry in LEGAL_DOCS.
LEGAL_DOCS = ['privacy', 'terms', 'refund', 'risk']


def load_legal(lang, slug):
    """Read one legal document: its front-matter facts and its markdown body."""
    path = os.path.join(ROOT, 'data/legal/%s/%s.md' % (lang, slug))
    text = open(path, encoding='utf-8').read()
    meta = {}
    m = re.match(r'<!--(.*?)-->\\s*', text, re.S)
    if m:
        for line in m.group(1).strip().split('\\n'):
            if ':' in line:
                k, v = line.split(':', 1)
                meta[k.strip()] = v.strip()
        text = text[m.end():]
    return meta, text


def _inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r'\\*\\*(.+?)\\*\\*', r'<strong>\\1</strong>', text)

    def link(m):
        url = m.group(2)
        ext = ' rel="noopener" target="_blank"' if url.startswith('http') else ''
        return '<a href="%s"%s>%s</a>' % (url, ext, m.group(1))

    return re.sub(r'\\[([^\\]]+)\\]\\(([^)\\s]+)\\)', link, text)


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

    for raw in md.split('\\n'):
        line = raw.rstrip()
        if not line.strip():
            flush_para()
            flush_list()
            continue
        m = re.match(r'^(#{2,3})\\s+(.*)$', line)
        if m:
            flush_para()
            flush_list()
            tag = 'h2' if len(m.group(1)) == 2 else 'h3'
            out.append('<%s>%s</%s>' % (tag, _inline(m.group(2)), tag))
            continue
        m = re.match(r'^[-*]\\s+(.*)$', line)
        if m:
            flush_para()
            if not lst or lst[0] != 'ul':
                flush_list()
                lst = ('ul', [])
            lst[1].append(m.group(1))
            continue
        m = re.match(r'^\\d+\\.\\s+(.*)$', line)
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
    return '\\n'.join(out)


def legal_parts(lang, slug):
    """The h1, the lede paragraph, the 'last updated' line, and the rest as html."""
    meta, md = load_legal(lang, slug)
    lines = [l.strip() for l in md.strip().split('\\n')]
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
    body = '\\n'.join(lines[i:])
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


'''

anchor = '# ---------------------------------------------------------------- bidi'
assert s.count(anchor) == 1
s = s.replace(anchor, LEGAL + anchor)

# sitemap: the four documents, both languages
old_sitemap = "    pages = ['', 'ea/', 'strategies/', 'request/'] + ['strategies/%s/' % st['slug'] for st in STRATS] + \\"
new_sitemap = "    pages = ['', 'ea/', 'strategies/', 'request/'] + ['%s/' % d for d in LEGAL_DOCS] + \\\n            ['strategies/%s/' % st['slug'] for st in STRATS] + \\"
assert s.count(old_sitemap) == 1
s = s.replace(old_sitemap, new_sitemap)

# main(): write the four documents for each language
old_main = """        for st in STRATS:
            full = prefix(lang) + 'strategies/%s/index.html' % st['slug']
            globals()['_PAGE'] = 'strategies/%s/index.html' % st['slug']
            written.append(write(full, build_strategy_v2(lang, full.count('/'), st)))"""
new_main = old_main + """
        for slug in LEGAL_DOCS:
            full = prefix(lang) + '%s/index.html' % slug
            written.append(write(full, build_legal(lang, full.count('/'), slug)))"""
assert s.count(old_main) == 1
s = s.replace(old_main, new_main)

io.open(p, 'w', encoding='utf-8').write(s)
ast.parse(s)
print('build.py: legal builder wired')
