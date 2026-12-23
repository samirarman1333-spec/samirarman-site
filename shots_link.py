import subprocess, time, sys
from playwright.sync_api import sync_playwright

srv = subprocess.Popen(['python3', '-m', 'http.server', '8801', '--directory', 'docs'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='chrome', args=['--no-sandbox', '--hide-scrollbars'])
        shots = [
            ('/', 1440, 900, 'link-home-1440.png'),
            ('/ar/', 1440, 900, 'link-home-ar-1440.png'),
            ('/ea/hedging-forex-ea1/', 1440, 900, 'link-ea-1440.png'),
            ('/ar/ea/hedging-forex-ea1/', 390, 844, 'link-ea-ar-390.png'),
            ('/', 390, 844, 'link-home-390.png'),
        ]
        for path, w, h, name in shots:
            ctx = b.new_context(viewport={'width': w, 'height': h},
                                is_mobile=(w < 500), device_scale_factor=2 if w < 500 else 1,
                                has_touch=(w < 500))
            p = ctx.new_page()
            p.goto('http://127.0.0.1:8801' + path, wait_until='load', timeout=30000)
            p.wait_for_timeout(400)
            info = p.evaluate("()=>({title:document.title, sw:document.documentElement.scrollWidth, iw:innerWidth})")
            print(path, w, info)
            p.screenshot(path='/downloads/' + name)
            ctx.close()
        b.close()
finally:
    srv.terminate()
