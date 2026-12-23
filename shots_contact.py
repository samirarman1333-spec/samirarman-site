import subprocess, time
from playwright.sync_api import sync_playwright

srv = subprocess.Popen(['python3', '-m', 'http.server', '8805', '--directory', 'docs'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='chrome', args=['--no-sandbox', '--hide-scrollbars'])
        for path, name in (('/index.html#contact', 'contact-en.png'), ('/ar/index.html#contact', 'contact-ar.png')):
            ctx = b.new_context(viewport={'width': 1440, 'height': 1000})
            p = ctx.new_page()
            p.goto('http://127.0.0.1:8805' + path, wait_until='load', timeout=30000)
            p.wait_for_timeout(500)
            p.evaluate("()=>{const f=document.querySelector('.site-foot'); if(f) f.scrollIntoView({block:'end'});}")
            p.wait_for_timeout(300)
            print(name, p.evaluate("()=>({mail: !!document.querySelector('a[href^=\"mailto:\"]'), yt: !!document.querySelector('a[href*=\"youtube\"]')})"))
            p.screenshot(path='/downloads/' + name)
            ctx.close()
        b.close()
finally:
    srv.terminate()
