import io
p = 'install_covers_webp.py'
s = io.open(p, encoding='utf-8').read()
old = """white = []
for fn in sorted(os.listdir(ROOT)):
    if not fn.endswith('.webp'):
        continue
    im = Image.open(os.path.join(ROOT, fn)).convert('RGB')
    w, h = im.size
    corners = [im.getpixel((1, 1)), im.getpixel((w - 2, 1)), im.getpixel((1, h - 2)), im.getpixel((w - 2, h - 2))]
    if all(min(c) >= 246 for c in corners):
        white.append(fn[:-5])"""
new = """# multiply only where the ground is genuinely white all round the edge: a grey or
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
        white.append(fn[:-5])"""
assert s.count(old) == 1
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8').write(s)
print('detection tightened')
