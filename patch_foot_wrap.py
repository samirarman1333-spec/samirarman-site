import io

extra = """
/* the footer contact row wraps instead of pushing past the wrap in either direction */
.site-foot .wrap { flex-wrap: wrap; }
.site-foot .foot-contact { flex: 1 1 100%; display: flex; flex-wrap: wrap; align-items: baseline;
  min-width: 0; }
.site-foot .foot-contact a { overflow-wrap: anywhere; }
"""

for p in ('assets/design/pages/page.css', 'assets/design/pages/index.css'):
    s = io.open(p, encoding='utf-8').read()
    if '.foot-contact { flex: 1 1 100%' not in s:
        io.open(p, 'a', encoding='utf-8').write(extra)
        print('appended wrap fix to', p)
