import subprocess, time
from playwright.sync_api import sync_playwright

srv = subprocess.Popen(['python3','-m','http.server','8833','--directory','docs'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='chrome', args=['--no-sandbox','--hide-scrollbars'])
        for w, h, mob, tag in ((390, 844, True, '390'), (1280, 900, False, '1280')):
            kw = dict(viewport={'width': w, 'height': h})
            if mob:
                kw.update(is_mobile=True, device_scale_factor=2, has_touch=True)
            ctx = b.new_context(**kw)
            p = ctx.new_page()
            for anchor, out in (('questions', 'bd-faq'), ('prices', 'bd-prices')):
                p.goto('http://127.0.0.1:8833/ar/#%s' % anchor, wait_until='load')
                p.wait_for_timeout(700)
                p.screenshot(path='/downloads/%s-%s.png' % (out, tag))
            p.goto('http://127.0.0.1:8833/ar/', wait_until='load')
            p.wait_for_timeout(500)
            p.screenshot(path='/downloads/bd-top-%s.png' % tag)
            p.goto('http://127.0.0.1:8833/ar/request/', wait_until='load')
            p.wait_for_timeout(500)
            p.screenshot(path='/downloads/bd-request-%s.png' % tag, full_page=(tag == '390'))
            p.goto('http://127.0.0.1:8833/ar/ea/smart-hedging-armor/', wait_until='load')
            p.wait_for_timeout(500)
            p.screenshot(path='/downloads/bd-ea-%s.png' % tag)
            print(tag, p.evaluate("()=>({vw:innerWidth, sw:document.documentElement.scrollWidth})"))
            ctx.close()
        b.close()
finally:
    srv.terminate()
