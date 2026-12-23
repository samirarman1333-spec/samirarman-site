import subprocess, time
from playwright.sync_api import sync_playwright

srv = subprocess.Popen(['python3', '-m', 'http.server', '8841', '--directory', 'docs'],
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
            for path, out in (('/privacy/', 'legal-privacy'), ('/ar/privacy/', 'legal-privacy-ar'),
                              ('/terms/', 'legal-terms'), ('/ar/refund/', 'legal-refund-ar')):
                p.goto('http://127.0.0.1:8841' + path, wait_until='load')
                p.wait_for_timeout(500)
                print(out, tag, p.evaluate("()=>({vw:innerWidth, sw:document.documentElement.scrollWidth})"))
                p.screenshot(path='/downloads/%s-%s.png' % (out, tag))
            # footer at the bottom of the home page
            p.goto('http://127.0.0.1:8841/ar/', wait_until='load')
            p.wait_for_timeout(400)
            p.evaluate("()=>window.scrollTo(0, document.body.scrollHeight)")
            p.wait_for_timeout(400)
            p.screenshot(path='/downloads/legal-foot-ar-%s.png' % tag)
            p.goto('http://127.0.0.1:8841/', wait_until='load')
            p.wait_for_timeout(400)
            p.evaluate("()=>window.scrollTo(0, document.body.scrollHeight)")
            p.wait_for_timeout(400)
            p.screenshot(path='/downloads/legal-foot-en-%s.png' % tag)
            ctx.close()
        # the two swapped plates on the catalogue index
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True,
                            device_scale_factor=2, has_touch=True)
        p = ctx.new_page()
        p.goto('http://127.0.0.1:8841/ea/', wait_until='load')
        p.wait_for_timeout(700)
        for slug in ('forex-safety', 'golden-gap-zone-recovery'):
            el = p.query_selector('a[href$="/ea/%s/"] img' % slug)
            if el:
                el.scroll_into_view_if_needed()
                p.wait_for_timeout(400)
                card = el.evaluate_handle("e=>e.closest('a')")
                card.screenshot(path='/downloads/plate-%s-390.png' % slug)
                print('plate', slug, el.evaluate("e=>({src:e.currentSrc||e.src, w:e.naturalWidth, h:e.naturalHeight})"))
        ctx.close()
        b.close()
finally:
    srv.terminate()
