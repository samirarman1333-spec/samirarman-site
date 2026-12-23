"""Install the square MQL5 covers the artwork agent delivered, keeping the slugs.

Batch 1: ten files, forex-safety held back by the parent.
Batch 2: ten files.
Stored as 800x800 webp behind assets/img/cover/<slug>.webp, transparency kept.
A cover whose corners are pure white is recorded so the page can blend it into the
paper instead of showing a white square.
"""
import os, json
from PIL import Image

ROOT = 'assets/img/cover'
os.makedirs(ROOT, exist_ok=True)

FILES = [
    ('arman-flying-different', '/downloads/arman-flying-different-988baa50.png'),
    ('arman-flying-ea-x3', '/downloads/arman-flying-ea-x3-e55eb5fd.png'),
    ('arman-flying-martingale', '/downloads/arman-flying-martingale-cc158f33.png'),
    ('arman-gold-sniper', '/downloads/arman-gold-sniper-295e39a4.png'),
    ('arman-gold-sniper-mt5', '/downloads/arman-gold-sniper-mt5-c6d31bbd.png'),
    ('btc-usd-smart-ea-x1', '/downloads/btc-usd-smart-ea-x1-dc3fab83.png'),
    ('currency-strength-master-ea', '/downloads/currency-strength-master-ea-9fb7dbe5.png'),
    ('forex-dream-x', '/downloads/forex-dream-x-7339c575.png'),
    ('forex-safety-ea2', '/downloads/forex-safety-ea2-4b91deed.png'),
    ('gold-gap-trading-ea', '/downloads/gold-gap-trading-ea-f0b517e8.png'),
    ('gold-hedging-ea', '/downloads/gold-hedging-ea-44072146.png'),
    ('gold-martingale-smart-ea', '/downloads/gold-martingale-smart-ea-8a319f44.png'),
    ('gold-smart-ea-x2', '/downloads/gold-smart-ea-x2-7bd500cb.png'),
    ('gold-synergy-pro', '/downloads/gold-synergy-pro-d659395d.png'),
    ('golden-gap-hunter', '/downloads/golden-gap-hunter-21ee5313.png'),
    ('golden-gap-zone-recovery', '/downloads/golden-gap-zone-recovery-a6254a06.png'),
    ('hedge-gold-smart-arman', '/downloads/hedge-gold-smart-arman-fc40ecb8.png'),
    ('hedging-forex-ea1', '/downloads/hedging-forex-ea1-3add97d1.png'),
    ('hedging-forex-ea1-mt5-ar', '/downloads/hedging-forex-ea1-mt5-ar-6d331724.png'),
]

white = []
for slug, src in FILES:
    im = Image.open(src)
    print('%-30s %s %s' % (slug, im.size, im.mode), end=' ')
    if im.mode not in ('RGB', 'RGBA'):
        im = im.convert('RGBA')
    dst = os.path.join(ROOT, slug + '.webp')
    im.save(dst, 'WEBP', quality=88, method=6)
    out = Image.open(dst)
    # a pure or near-pure white ground at all four corners
    rgb = out.convert('RGB')
    w, h = rgb.size
    corners = [rgb.getpixel((1, 1)), rgb.getpixel((w - 2, 1)), rgb.getpixel((1, h - 2)), rgb.getpixel((w - 2, h - 2))]
    near_white = all(min(c) >= 246 for c in corners)
    if near_white:
        white.append(slug)
    print('->', out.size, 'white ground' if near_white else '')

print('\nwhite-ground covers:', white)
json.dump(sorted(white), open('data/cover-white-ground.json', 'w'), indent=1)
