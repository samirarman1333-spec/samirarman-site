from PIL import Image
import os

for slug in ('gold-smart-ea-x2', 'hedging-forex-ea4', 'hedging-forex-ea1', 'ninja-forex-ea'):
    im = Image.open('assets/img/cover/%s.webp' % slug).convert('RGB')
    w, h = im.size
    pts = []
    for i in range(0, w, 8):
        pts.append(im.getpixel((i, 2)))
        pts.append(im.getpixel((i, h - 3)))
    for j in range(0, h, 8):
        pts.append(im.getpixel((2, j)))
        pts.append(im.getpixel((w - 3, j)))
    bright = [min(p) for p in pts]
    bright.sort()
    mean = sum(bright) / len(bright)
    p90 = bright[int(len(bright) * 0.9)]
    print('%-20s border mean %.1f  p90 %.0f  min %.0f  max %.0f' % (slug, mean, p90, bright[0], bright[-1]))
