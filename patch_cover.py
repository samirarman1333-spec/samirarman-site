import os, io, ast
from PIL import Image

# --- install the approved cover ---------------------------------------------
src = '/downloads/ea-plate-smart-hedging-armor-993bc853.png'
outdir = 'assets/img/cover'
os.makedirs(outdir, exist_ok=True)
im = Image.open(src).convert('RGB')
im.save(os.path.join(outdir, 'smart-hedging-armor.webp'), 'WEBP', quality=88, method=6)
print('installed', os.path.join(outdir, 'smart-hedging-armor.webp'), im.size)

# also copy the flat file next to the others, for the build to pick up in docs/
import shutil
os.makedirs('docs/assets/img/cover', exist_ok=True)
shutil.copy(os.path.join(outdir, 'smart-hedging-armor.webp'),
            'docs/assets/img/cover/smart-hedging-armor.webp')

# --- fix the lookup: approved directory only --------------------------------
p = 'build.py'
s = io.open(p, encoding='utf-8').read()
old = """    candidates = ['assets/img/cover/%s.webp' % slug,
                  'assets/img/cover-%s.webp' % slug,
                  'assets/img/cover-%s-%s.webp' % (slug, plat)]"""
new = """    candidates = ['assets/img/cover/%s.webp' % slug]"""
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8').write(s)
ast.parse(s)
print('lookup now reads only assets/img/cover/<slug>.webp')

# --- the facade's overlaid name duplicated the thumbnail's own title --------
p = 'assets/design/pages/page.css'
c = io.open(p, encoding='utf-8').read()
c = c.replace(".ea-one .video-title { position: absolute; inset-inline-start: 24px; bottom: 46px;\n  font-family: var(--serif); font-size: var(--t-24); color: #fff; text-align: start; }",
              ".ea-one .video-title { display: none; }")
io.open(p, 'w', encoding='utf-8').write(c)
print('overlay name removed from the facade')
