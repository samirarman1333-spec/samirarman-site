"""Batch 3 of the square covers: nine files, plus the MT5 build that shares the
same picture as the MT4 one (the two MQL5 listings use one image, so the files are
byte-identical on purpose)."""
import os, json, shutil
from PIL import Image

ROOT = 'assets/img/cover'
FILES = [
    ('hedging-forex-ea4', '/downloads/hedging-forex-ea4-fe09e083.png'),
    ('market-pressure-sensor-pro', '/downloads/market-pressure-sensor-pro-6d3419f9.png'),
    ('mosalah-ea', '/downloads/mosalah-ea-953b9632.png'),
    ('ninja-forex-ea', '/downloads/ninja-forex-ea-a3f2d479.png'),
    ('recovery-zone-ea5', '/downloads/recovery-zone-ea5-01fc8965.png'),
    ('smart-counter-grid-pro', '/downloads/smart-counter-grid-pro-1d93fe7d.png'),
    ('smart-hedging-armor', '/downloads/smart-hedging-armor-2122adf9.png'),
    ('smart-pending-breakout-ea', '/downloads/smart-pending-breakout-ea-3279c1d0.png'),
    ('the-king-hedging-forex', '/downloads/the-king-hedging-forex-81c50c05.png'),
]

white = set(json.load(open('data/cover-white-ground.json')))
for slug, src in FILES:
    im = Image.open(src)
    if im.mode not in ('RGB', 'RGBA'):
        im = im.convert('RGBA')
    dst = os.path.join(ROOT, slug + '.webp')
    im.save(dst, 'WEBP', quality=88, method=6)
    out = Image.open(dst)
    rgb = out.convert('RGB')
    w, h = rgb.size
    corners = [rgb.getpixel((1, 1)), rgb.getpixel((w - 2, 1)), rgb.getpixel((1, h - 2)), rgb.getpixel((w - 2, h - 2))]
    if all(min(c) >= 246 for c in corners):
        white.add(slug)
    print('%-30s %s -> %s %s' % (slug, im.size, out.size, 'white ground' if slug in white else ''))

# the MT5 build shares the MT4 artwork: same bytes, no variation
shutil.copyfile(os.path.join(ROOT, 'smart-hedging-armor.webp'),
                os.path.join(ROOT, 'smart-hedging-armor-mt5.webp'))
print('smart-hedging-armor-mt5  copied byte-identical')

json.dump(sorted(white), open('data/cover-white-ground.json', 'w'), indent=1)
print('white ground:', sorted(white))
