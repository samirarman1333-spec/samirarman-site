import subprocess, time
from playwright.sync_api import sync_playwright

srv = subprocess.Popen(['python3', '-m', 'http.server', '8807', '--directory', 'docs'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='chrome', args=['--no-sandbox', '--hide-scrollbars'])
        for path, name, anchor in (('/index.html', 'home-eas-en.png', 'eas'),
                                   ('/ar/index.html', 'home-eas-ar.png', 'eas'),
                                   ('/ea/index.html', 'cat-top-en.png', 'top')):
            ctx = b.new_context(viewport={'width': 1440, 'height': 1000})
            p = ctx.new_page()
            p.goto('http://127.0.0.1:8807' + path, wait_until='load', timeout=30000)
            p.wait_for_timeout(400)
            if anchor != 'top':
                p.evaluate("(a)=>document.getElementById(a).scrollIntoView({block:'start'})", anchor)
            p.wait_for_timeout(300)
            print(name, p.evaluate("()=>({sw:document.documentElement.scrollWidth, iw:innerWidth})"))
            p.screenshot(path='/downloads/' + name)
            ctx.close()
        b.close()
finally:
    srv.terminate()
