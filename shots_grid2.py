import subprocess, time
from playwright.sync_api import sync_playwright

srv = subprocess.Popen(['python3', '-m', 'http.server', '8854', '--directory', 'docs'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='chrome', args=['--no-sandbox', '--hide-scrollbars'])
        for w, h, mob, tag in ((390, 844, True, '390'), (1280, 900, False, '1280')):
            kw = dict(viewport={'width': w, 'height': h})
            if mob:
                kw.update(is_mobile=True, device_scale_factor=2, has_touch=True)
            ctx = b.new_context(**kw)
            p = ctx.new_page()
            for path, name in (('/ea/', 'gv-en'), ('/ar/ea/', 'gv-ar')):
                p.goto('http://127.0.0.1:8854' + path, wait_until='load')
                p.wait_for_timeout(600)
                for off in (500, 1200, 1900):
                    p.evaluate('window.scrollTo(0, %d)' % off)
                    p.wait_for_timeout(900)
                    p.screenshot(path='/downloads/%s-%s-%d.png' % (name, tag, off))
            ctx.close()
        b.close()
finally:
    srv.terminate()
print('done')
