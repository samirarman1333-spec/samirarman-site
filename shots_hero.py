import subprocess, time
from playwright.sync_api import sync_playwright

srv = subprocess.Popen(['python3', '-m', 'http.server', '8804', '--directory', 'docs'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='chrome', args=['--no-sandbox', '--hide-scrollbars'])
        for path, name in (('/index.html', 'hero-en.png'), ('/ar/index.html', 'hero-ar.png')):
            ctx = b.new_context(viewport={'width': 1440, 'height': 1000})
            p = ctx.new_page()
            p.goto('http://127.0.0.1:8804' + path, wait_until='load', timeout=30000)
            p.wait_for_timeout(400)
            p.screenshot(path='/downloads/' + name)
            ctx.close()
        # anchor check: does #prices land on the prices section
        ctx = b.new_context(viewport={'width': 1440, 'height': 900})
        p = ctx.new_page()
        p.goto('http://127.0.0.1:8804/index.html#prices', wait_until='load')
        p.wait_for_timeout(500)
        print('scrollY after #prices:', p.evaluate('()=>window.scrollY'))
        print('prices top:', p.evaluate("()=>{const e=document.getElementById('prices'); return e?Math.round(e.getBoundingClientRect().top):null}"))
        b.close()
finally:
    srv.terminate()
