from playwright.sync_api import sync_playwright
from PIL import Image

BASE = 'https://samirarman1333-spec.github.io/samirarman-site-2'
OUT = []

with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', args=['--no-sandbox', '--hide-scrollbars'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True,
                        device_scale_factor=2, has_touch=True)
    p = ctx.new_page()
    for path, name in (('/', 'livefoot-en'), ('/ar/', 'livefoot-ar')):
        p.goto(BASE + path, wait_until='load')
        p.wait_for_timeout(500)
        p.evaluate("()=>window.scrollTo(0, document.body.scrollHeight)")
        p.wait_for_timeout(500)
        f = p.query_selector('.site-foot')
        f.screenshot(path='/downloads/%s.png' % name)
        OUT.append(name)
    ctx.close()
    b.close()

for name in OUT:
    im = Image.open('/downloads/%s.png' % name)
    print(name, im.size)
