#!/usr/bin/env python3
"""Screenshot helper: exact viewport widths, full page, real Chrome.

  python3 tools/shots.py <outdir> <width> <url> [name]

Uses the Chrome already on the machine through Playwright, so nothing is
downloaded and the rendering matches a real browser. Lazy images are given
time to load by scrolling the page to the bottom first.
"""
import sys
import time

from playwright.sync_api import sync_playwright


def shoot(page, url, out, width, full=True, wait=900):
    page.set_viewport_size({'width': width, 'height': 900})
    page.goto(url, wait_until='load')
    # walk down the page so lazy images decode, then come back
    page.evaluate('''async () => {
      const h = document.body.scrollHeight;
      for (let y = 0; y < h; y += 700) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 40)); }
      window.scrollTo(0, 0);
      await Promise.all(Array.from(document.images).filter(i => !i.complete).map(i => new Promise(r => { i.onload = i.onerror = r; })));
    }''')
    time.sleep(wait / 1000)
    page.screenshot(path=out, full_page=full)
    return out


if __name__ == '__main__':
    outdir, width, url = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    name = sys.argv[4] if len(sys.argv) > 4 else 'shot'
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='chrome', args=['--no-sandbox', '--hide-scrollbars'])
        ctx = browser.new_context(viewport={'width': width, 'height': 900}, device_scale_factor=1)
        page = ctx.new_page()
        path = shoot(page, url, '%s/%s.png' % (outdir, name), width)
        print('wrote', path)
        browser.close()
