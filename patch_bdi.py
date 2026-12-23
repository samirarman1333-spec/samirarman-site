import io, ast

p = 'build.py'
s = io.open(p, encoding='utf-8').read()

anchor = """# ---------------------------------------------------------------- write
def write(path, content):
    full = os.path.join(DIST, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'w', encoding='utf-8') as fh:
        fh.write(content)
    return full
"""
assert s.count(anchor) == 1

new = '''# ---------------------------------------------------------------- bidi
# A Latin run inside Arabic prose drags neighbouring punctuation with it: "(...mq4 ...)"
# loses its bracket to the left-hand side of the run. Each Latin run is wrapped in
# <bdi> so it is isolated and the sentence keeps its own brackets and commas.
BDI_RUN = re.compile(r'\\.?[A-Za-z0-9]+(?:[.:/+%$#_@\\-\\u2013][A-Za-z0-9]+)*')


def _bdi_segment(text):
    return BDI_RUN.sub(lambda m: '<bdi>%s</bdi>' % m.group(0), text)


def bdi_isolate(page):
    """Wrap every Latin run in <bdi>, in body text only (never in tags, scripts or styles)."""
    i = page.find('<body')
    if i < 0:
        return page
    head, body = page[:i], page[i:]
    blocks = re.split(r'(<script\\b.*?</script>|<style\\b.*?</style>)', body, flags=re.S)
    out = []
    for k, block in enumerate(blocks):
        if k % 2:                      # a script or style block: leave it untouched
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
    full = os.path.join(DIST, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'w', encoding='utf-8') as fh:
        fh.write(content)
    return full
'''
s = s.replace(anchor, new)
io.open(p, 'w', encoding='utf-8').write(s)
ast.parse(s)
print('build.py: bdi isolation wired into write()')
