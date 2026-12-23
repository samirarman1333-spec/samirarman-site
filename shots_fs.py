import subprocess, time
from playwright.sync_api import sync_playwright

srv = subprocess.Popen(['python3', '-m', 'http.server', '8855', '--directory', 'docs'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='chrome', args=['--no-sandbox', '--hide-scrollbars'])
        for w, h, mob, tag in ((390, 844, True, '390'),):
            kw = dict(viewport={'width': w, 'height': h})
            if mob:
                kw.update(is_mobile=True, device_scale_factor=2, has_touch=True)
            ctx = b.new_context(**kw)
            p = ctx.new_page()
            for path, name in (('/ea/forex-safety/', 'fs-en'), ('/ar/ea/forex-safety/', 'fs-ar')):
                p.goto('http://127.0.0.1:8855' + path, wait_until='load')
                p.wait_for_timeout(700)
                print(name, p.evaluate("""()=>({sw:document.documentElement.scrollWidth,
                    tag:(document.querySelector('.ea-plat .tag')||{}).textContent||null,
                    cover:!!document.querySelector('.ea-cover')})"""))
                p.screenshot(path='/downloads/%s-%s.png' % (name, tag))
            ctx.close()
        b.close()
finally:
    srv.terminate()
