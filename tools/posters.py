#!/usr/bin/env python3
"""Title cards for the video facades.

The video itself is never loaded until the visitor presses play; until then the
page shows one of these. Drawn here rather than lifted from a thumbnail so the
card stays sharp at any width and matches the site.

Run: python3 tools/posters.py
"""
import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets/img/strategy')
W, H = 1280, 720

SERIF = '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'
SERIF_R = '/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf'
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
ARABIC = '/usr/share/fonts/truetype/noto/NotoSansArabic-SemiBold.ttf'
ARABIC_R = '/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf'

INK_TOP, INK_BOT = (30, 36, 46), (9, 12, 16)
GOLD = (176, 138, 62)
PAPER = (240, 235, 223)
FAINT = (150, 156, 166)


def ground():
    img = Image.new('RGB', (W, H), INK_BOT)
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = (y / (H - 1)) ** 0.9
        d.line([(0, y), (W, y)], fill=(
            int(INK_TOP[0] + (INK_BOT[0] - INK_TOP[0]) * t),
            int(INK_TOP[1] + (INK_BOT[1] - INK_TOP[1]) * t),
            int(INK_TOP[2] + (INK_BOT[2] - INK_TOP[2]) * t)))
    # a wide, very soft light behind the title
    glow = Image.new('L', (W, H), 0)
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-W * 0.25, -H * 0.5, W * 0.85, H * 0.95], fill=26)
    from PIL import ImageFilter
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    img = Image.composite(Image.new('RGB', (W, H), (52, 60, 74)), img, glow)
    return img


def poster(name, eyebrow, title_lines, foot, rtl=False, title_font=SERIF, title_size=78,
           eyebrow_font=MONO, foot_font=MONO):
    img = ground()
    d = ImageDraw.Draw(img)
    pad = 86 if not rtl else 86
    anchor_x = W - pad if rtl else pad
    align = 'right' if rtl else 'left'

    f_eye = ImageFont.truetype(eyebrow_font, 21)
    f_title = ImageFont.truetype(title_font, title_size)
    f_foot = ImageFont.truetype(foot_font, 19)

    # eyebrow
    y = 210
    d.text((anchor_x, y), eyebrow, font=f_eye, fill=GOLD, anchor=('ra' if rtl else 'la'))
    y += 46

    # hairline under the eyebrow
    if rtl:
        d.line([(anchor_x - 118, y), (anchor_x, y)], fill=(176, 138, 62, 120), width=2)
    else:
        d.line([(anchor_x, y), (anchor_x + 118, y)], fill=(176, 138, 62, 120), width=2)
    y += 44

    for line in title_lines:
        d.text((anchor_x, y), line, font=f_title, fill=PAPER, anchor=('ra' if rtl else 'la'))
        y += int(title_size * 1.16)

    # foot
    d.text((anchor_x, H - 96), foot, font=f_foot, fill=FAINT, anchor=('ra' if rtl else 'la'))

    path = os.path.join(OUT, name + '.webp')
    img.save(path, 'WEBP', quality=88, method=6)
    print('wrote', os.path.relpath(path, ROOT), os.path.getsize(path) // 1024, 'KB')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    poster('hedging-video',
           'STRATEGY 01  ·  HEDGING',
           ['Two directions,', 'one basket.'],
           'Samir Arman   ·   8 minutes   ·   YouTube')
    poster('hedging-video-ar',
           'الاستراتيجية 01، الهيدج',
           ['اتجاهان،', 'وسلة واحدة.'],
           'سمير أرمان، ٨ دقائق، يوتيوب',
           rtl=True, title_font=ARABIC, title_size=72, eyebrow_font=ARABIC_R, foot_font=ARABIC_R)
    poster('hedging-mistakes',
           'WATCH NEXT  ·  RISK',
           ['The hedging mistakes', 'that cost thousands.'],
           'Samir Arman   ·   YouTube')


def ea_posters():
    """One title card per EA that has a video. Same ground, same rule, so the
    pages look like one set even though the EAs are different products."""
    import json
    root = ROOT
    vids = json.load(open(os.path.join(root, 'data/eas-video.json'), encoding='utf-8'))
    eas = {e['slug']: e for e in json.load(open(os.path.join(root, 'data/eas.json'), encoding='utf-8'))}
    fam = {'hedging': 'HEDGING', 'gold': 'GOLD', 'grid': 'GRID', 'breakout': 'BREAKOUT',
           'trend': 'TREND', 'protect': 'PROTECTION'}
    out = os.path.join(root, 'assets/img/ea-video')
    os.makedirs(out, exist_ok=True)
    for slug, vid in vids.items():
        e = eas.get(slug)
        if not e:
            continue
        name = e['name']
        # split a long name over two lines at the last space before the middle
        if len(name) > 22 and ' ' in name:
            words = name.split()
            mid = len(words) // 2
            lines = [' '.join(words[:mid]), ' '.join(words[mid:])]
        else:
            lines = [name]
        img = ground()
        d = ImageDraw.Draw(img)
        f_eye = ImageFont.truetype(MONO, 21)
        f_t = ImageFont.truetype(SERIF, 74 if len(lines) > 1 else 84)
        f_f = ImageFont.truetype(MONO, 19)
        d.text((86, 210), '%s  ·  %s  ·  VIDEO' % (e['platform'], fam[e['family']]), font=f_eye, fill=GOLD)
        d.line([(86, 258), (204, 258)], fill=(176, 138, 62), width=2)
        y = 300
        for ln in lines:
            d.text((86, y), ln, font=f_t, fill=PAPER)
            y += int((74 if len(lines) > 1 else 84) * 1.16)
        d.text((86, H - 96), 'Samir Arman  ·  %s' % e['platform'], font=f_f, fill=FAINT)
        img.save(os.path.join(out, slug + '.webp'), 'WEBP', quality=86, method=6)
    print('ea posters:', len(vids))
