"""The artwork agent's own 800x800 webp set, copied as delivered, never re-encoded.
Batches 1 to 3. forex-safety stays on hold until the parent says otherwise.
White-ground logos are detected from the corners of the delivered file so the page
can blend them into the paper instead of showing a lighter square.
"""
import os, json, shutil
from PIL import Image

ROOT = 'assets/img/cover'
BATCH = [
    # batch 1
    ('arman-flying-different', '/downloads/arman-flying-different-89f27bf1.webp'),
    ('arman-flying-ea-x3', '/downloads/arman-flying-ea-x3-e6c011f9.webp'),
    ('arman-flying-martingale', '/downloads/arman-flying-martingale-c9bbfd55.webp'),
    ('arman-gold-sniper', '/downloads/arman-gold-sniper-c49c58cb.webp'),
    ('arman-gold-sniper-mt5', '/downloads/arman-gold-sniper-mt5-571ff4f5.webp'),
    ('btc-usd-smart-ea-x1', '/downloads/btc-usd-smart-ea-x1-6ab43209.webp'),
    ('currency-strength-master-ea', '/downloads/currency-strength-master-ea-c6dbc78f.webp'),
    ('forex-dream-x', '/downloads/forex-dream-x-e91217e0.webp'),
    ('forex-safety-ea2', '/downloads/forex-safety-ea2-0455bcdd.webp'),
    # batch 2
    ('gold-gap-trading-ea', '/downloads/gold-gap-trading-ea-3c2b1328.webp'),
    ('gold-hedging-ea', '/downloads/gold-hedging-ea-1af9b9be.webp'),
    ('gold-martingale-smart-ea', '/downloads/gold-martingale-smart-ea-dcb8ccd2.webp'),
    ('gold-smart-ea-x2', '/downloads/gold-smart-ea-x2-fc9b5833.webp'),
    ('gold-synergy-pro', '/downloads/gold-synergy-pro-458ae6db.webp'),
    ('golden-gap-hunter', '/downloads/golden-gap-hunter-8ff42b60.webp'),
    ('golden-gap-zone-recovery', '/downloads/golden-gap-zone-recovery-347812cb.webp'),
    ('hedge-gold-smart-arman', '/downloads/hedge-gold-smart-arman-3d44fae8.webp'),
    ('hedging-forex-ea1', '/downloads/hedging-forex-ea1-22eca022.webp'),
    ('hedging-forex-ea1-mt5-ar', '/downloads/hedging-forex-ea1-mt5-ar-46c8ffc3.webp'),
    # batch 3
    ('hedging-forex-ea4', '/downloads/hedging-forex-ea4-c8ab468b.webp'),
    ('market-pressure-sensor-pro', '/downloads/market-pressure-sensor-pro-b125a4be.webp'),
    ('mosalah-ea', '/downloads/mosalah-ea-385ccaf6.webp'),
    ('ninja-forex-ea', '/downloads/ninja-forex-ea-4ff938c3.webp'),
    ('recovery-zone-ea5', '/downloads/recovery-zone-ea5-ff51d125.webp'),
    ('smart-counter-grid-pro', '/downloads/smart-counter-grid-pro-120ef3b3.webp'),
    ('smart-hedging-armor', '/downloads/smart-hedging-armor-73aca2a3.webp'),
    ('smart-hedging-armor-mt5', '/downloads/smart-hedging-armor-mt5-73aca2a3.webp'),
    ('smart-pending-breakout-ea', '/downloads/smart-pending-breakout-ea-84635502.webp'),
    ('the-king-hedging-forex', '/downloads/the-king-hedging-forex-0a2f111a.webp'),
    # batch 4
    ('the-king-hedging-forex-2r', '/downloads/the-king-hedging-forex-2r-269bcea2.webp'),
    ('the-king-hedging-forex-2r-mt5', '/downloads/the-king-hedging-forex-2r-mt5-269bcea2.webp'),
    ('the-top-king-hedging-forex', '/downloads/the-top-king-hedging-forex-83de74a5.webp'),
    ('xau-smart-grid-pro', '/downloads/xau-smart-grid-pro-ae4a55b9.webp'),
    ('xau-smart-trend-ea-x1', '/downloads/xau-smart-trend-ea-x1-289ba7a2.webp'),
]
HOLD = ['forex-safety']

for slug, src in BATCH:
    dst = os.path.join(ROOT, slug + '.webp')
    shutil.copyfile(src, dst)
    im = Image.open(dst)
    print('%-30s %s %s %d KB' % (slug, im.size, im.mode, os.path.getsize(dst) // 1024))

# the two shared-picture pairs must stay byte-identical
for x, y in (('smart-hedging-armor', 'smart-hedging-armor-mt5'),
             ('the-king-hedging-forex-2r', 'the-king-hedging-forex-2r-mt5')):
    same = open(os.path.join(ROOT, x + '.webp'), 'rb').read() == open(os.path.join(ROOT, y + '.webp'), 'rb').read()
    print('%s / %s identical: %s' % (x, y, same))

# multiply only where the ground is genuinely white all round the edge: a grey or
# uneven border would turn into a visible panel, which is worse than the square
white = []
for fn in sorted(os.listdir(ROOT)):
    if not fn.endswith('.webp'):
        continue
    im = Image.open(os.path.join(ROOT, fn)).convert('RGB')
    w, h = im.size
    edge = []
    for i in range(0, w, 8):
        edge += [im.getpixel((i, 2)), im.getpixel((i, h - 3))]
    for j in range(0, h, 8):
        edge += [im.getpixel((2, j)), im.getpixel((w - 3, j))]
    if min(min(p) for p in edge) >= 250:
        white.append(fn[:-5])

json.dump(white, open('data/cover-white-ground.json', 'w'), indent=1)
print('\ninstalled:', len([f for f in os.listdir(ROOT) if f.endswith('.webp')]))
print('white ground:', white)
print('held back:', HOLD)
