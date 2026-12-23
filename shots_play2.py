import subprocess, time
from playwright.sync_api import sync_playwright

srv = subprocess.Popen(['python3', '-m', 'http.server', '8813', '--directory', 'docs'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='chrome', args=['--no-sandbox', '--hide-scrollbars'])
        for path, name in (('/ea/smart-hedging-armor/', 'play2-en-390.png'),
                           ('/ar/ea/smart-hedging-armor/', 'play2-ar-390.png')):
            ctx = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True,
                                device_scale_factor=2, has_touch=True)
            p = ctx.new_page()
            p.goto('http://127.0.0.1:8813' + path, wait_until='load')
            p.wait_for_timeout(500)
            p.evaluate("()=>document.querySelector('.ea-video').scrollIntoView({block:'center'})")
            p.wait_for_timeout(300)
            print(name, p.evaluate("()=>({vw:innerWidth, sw:document.documentElement.scrollWidth})"))
            p.screenshot(path='/downloads/' + name)
            ctx.close()
        b.close()
finally:
    srv.terminate()
