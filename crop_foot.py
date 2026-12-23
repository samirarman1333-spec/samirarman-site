from PIL import Image
for n in ('legal-foot-en-390', 'legal-foot-ar-390', 'legal-foot-en-1280', 'legal-foot-ar-1280'):
    im = Image.open('/downloads/%s.png' % n)
    w, h = im.size
    im.crop((0, int(h * 0.66), w, h)).save('/downloads/%s-crop.png' % n)
    print(n, im.size)
