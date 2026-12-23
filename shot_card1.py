import subprocess, time
from playwright.sync_api import sync_playwright

srv = subprocess.Popen(['python3', '-m', 'http.server', '8857', '--directory', 'docs'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='chrome', args=['--no-sandbox', '--hide-scrollbars'])
        for w, h, mob, tag in ((1280, 900, False, '1280'), (390, 844, True, '390')):
            kw = dict(viewport={'width': w, 'height': h})
            if mob:
                kw.update(is_mobile=True, device_scale_factor=2, has_touch=True)
            ctx = b.new_context(**kw)
            p = ctx.new_page()
            p.goto('http://127.0.0.1:8857/ea/', wait_until='load')
            p.evaluate("document.querySelectorAll('img').forEach(i=>i.loading='eager')")
            p.wait_for_timeout(1500)
            card = p.query_selector('.card.pick')
            print(tag, p.evaluate("""()=>{const c=document.querySelector('.card.pick');
              const im=c.querySelector('img'); const pl=c.querySelector('.plate');
              const ir=im.getBoundingClientRect(), pr=pl.getBoundingClientRect();
              return {src:im.getAttribute('src'), cls:pl.className,
                      plate:[Math.round(pr.width),Math.round(pr.height)],
                      img:[Math.round(ir.width),Math.round(ir.height)],
                      fit:getComputedStyle(im).objectFit};}"""))
            card.screenshot(path='/downloads/card1-%s.png' % tag)
            ctx.close()
        b.close()
finally:
    srv.terminate()
