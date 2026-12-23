#!/usr/bin/env python3
"""Make the video poster for an EA page from its YouTube thumbnail.

The videos on these products are shot upright, so YouTube's 4:3 thumbnail
letterboxes them with black bars down both sides. Dropped into the page's 16:9
facade those bars read as a fault, so the poster is the middle of the picture,
cropped to 16:9 and scaled up. Nothing is stretched: the crop keeps the aspect.

    python tools/make_poster.py hedging-forex-ea4 sYZ42-peYiU
    python tools/make_poster.py --all      # every page in data/ea-finished.json

Writes assets/img/ea-video/<slug>.webp at 1280x720. Needs ImageMagick (`magick`)
and network access to i.ytimg.com; run it locally, not in the Action.
"""
import json
import os
import subprocess
import sys
import tempfile
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1280, 720


def sh(*args):
    subprocess.run(args, check=True, capture_output=True)


def thumbnail(video_id, dest):
    for name in ('maxresdefault', 'sddefault', 'hqdefault'):
        url = 'https://i.ytimg.com/vi/%s/%s.jpg' % (video_id, name)
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                data = r.read()
        except Exception:
            continue
        # YouTube answers a missing size with a 120x90 grey placeholder, so the
        # size of the picture decides whether it is the real thumbnail
        if len(data) < 5000:
            continue
        open(dest, 'wb').write(data)
        return name
    raise SystemExit('no thumbnail for %s' % video_id)


def poster(slug, video_id):
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, 'thumb.jpg')
        got = thumbnail(video_id, src)
        # drop the letterbox, then take the middle band at 16:9
        out = subprocess.run(['magick', 'identify', '-format', '%w %h', src],
                             check=True, capture_output=True, text=True).stdout.split()
        width, height = int(out[0]), int(out[1])
        box = subprocess.run(['magick', src, '-fuzz', '6%', '-trim', '-format', '%w %h',
                              'info:'], check=True, capture_output=True, text=True).stdout.split()
        cw, ch = int(box[0]), int(box[1])
        if cw <= 0 or ch <= 0:
            cw, ch = width, height
        crop_h = min(ch, int(round(cw * 9 / 16)))
        if crop_h < ch:
            subprocess.run(['magick', src, '-fuzz', '6%', '-trim', '+repage',
                            '-gravity', 'center', '-crop', '%dx%d+0+0' % (cw, crop_h),
                            '+repage', '-resize', '%dx%d^' % (W, H),
                            '-gravity', 'center', '-extent', '%dx%d' % (W, H),
                            '-quality', '88', os.path.join(ROOT, 'assets/img/ea-video', slug + '.webp')],
                           check=True)
        else:
            subprocess.run(['magick', src, '-fuzz', '6%', '-trim', '+repage',
                            '-resize', '%dx%d^' % (W, H), '-gravity', 'center',
                            '-extent', '%dx%d' % (W, H), '-quality', '88',
                            os.path.join(ROOT, 'assets/img/ea-video', slug + '.webp')],
                           check=True)
        print('%s: %s thumbnail %dx%d, content %dx%d, cropped to %dx%d' %
              (slug, got, width, height, cw, ch, cw, crop_h))


def main():
    args = sys.argv[1:]
    finished = json.load(open(os.path.join(ROOT, 'data/ea-finished.json'), encoding='utf-8'))
    if args and args[0] == '--all':
        for slug, entry in sorted(finished.items()):
            poster(slug, entry['video'])
        return 0
    if len(args) != 2:
        print(__doc__)
        return 2
    poster(args[0], args[1])
    return 0


if __name__ == '__main__':
    sys.exit(main())
