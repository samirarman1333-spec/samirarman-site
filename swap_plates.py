"""Swap two catalogue plates for the graphics agent's replacements.

The rule they broke: no image on the site may look like a chart, a backtest, an
equity curve or a trading result. forex-safety.webp was a MetaTrader screenshot
with an equity graph and floating P/L; golden-gap-zone-recovery.webp was a rising
line with baked MT5 lettering. Both replacements are objects on a sand stage,
1152x864, no text, no chart. Nothing else installs.
"""
from PIL import Image

PAIRS = [
    ('/downloads/forex-safety-9ea8610a.png', 'assets/img/plate/forex-safety.webp'),
    ('/downloads/golden-gap-zone-recovery-ac256ef5.png', 'assets/img/plate/golden-gap-zone-recovery.webp'),
]

for src, dst in PAIRS:
    im = Image.open(src)
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGB')
    im = im.resize((1152, 864), Image.LANCZOS)
    im.save(dst, 'WEBP', quality=84, method=6)
    out = Image.open(dst)
    print(dst, out.size, out.mode)
