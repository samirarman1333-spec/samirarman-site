from playwright.sync_api import sync_playwright

base = 'https://samirarman1333-spec.github.io/samirarman-site-2'
shots = [('/ea/smart-hedging-armor/', 1440, 1000, 'live-ea-en.png'),
         ('/ar/ea/smart-hedging-armor/', 390, 844, 'live-ea-ar-390.png'),
         ('/', 1440, 1000, 'live-home.png')]
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', args=['--no-sandbox', '--hide-scrollbars'])
    for path, w, h, name in shots:
        ctx = b.new_context(viewport={'width': w, 'height': h}, is_mobile=(w < 500),
                            device_scale_factor=2 if w < 500 else 1, has_touch=(w < 500))
        p = ctx.new_page()
        p.goto(base + path, wait_until='load', timeout=45000)
        p.wait_for_timeout(700)
        print(name, p.evaluate("()=>({title:document.title, sw:document.documentElement.scrollWidth, iw:innerWidth})"))
        p.screenshot(path='/downloads/' + name)
        ctx.close()
    b.close()
