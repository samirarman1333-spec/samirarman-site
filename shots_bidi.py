import subprocess, time, os
from playwright.sync_api import sync_playwright

srv = subprocess.Popen(['python3','-m','http.server','8831','--directory','docs'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='chrome', args=['--no-sandbox','--hide-scrollbars'])
        jobs = [
            # (path, width, height, mobile, selector or None, out, full)
            ('/ar/', 390, 844, True, '#questions', '/downloads/ar390-faq.png', False),
            ('/ar/', 1280, 900, False, '#prices', '/downloads/ar1280-prices.png', False),
            ('/ar/', 1280, 900, False, '#questions', '/downloads/ar1280-faq.png', False),
            ('/ar/request/', 390, 844, True, None, '/downloads/ar390-request.png', True),
            ('/ar/ea/smart-hedging-armor/', 390, 844, True, None, '/downloads/ar390-ea.png', True),
            ('/ar/', 390, 844, True, None, '/downloads/ar390-head.png', False),
        ]
        for path, w, h, mob, sel, out, full in jobs:
            kw = dict(viewport={'width': w, 'height': h})
            if mob:
                kw.update(is_mobile=True, device_scale_factor=2, has_touch=True)
            ctx = b.new_context(**kw)
            p = ctx.new_page()
            p.goto('http://127.0.0.1:8831' + path, wait_until='load')
            p.wait_for_timeout(700)
            info = p.evaluate("()=>({vw:innerWidth, sw:document.documentElement.scrollWidth})")
            if sel:
                el = p.query_selector(sel)
                el.scroll_into_view_if_needed()
                p.wait_for_timeout(400)
                top = p.evaluate("()=>{const e=document.querySelector('%s');const r=e.getBoundingClientRect();"
                                 "const hd=document.querySelector('.site-head').getBoundingClientRect();"
                                 "return {target_top:+r.top.toFixed(1), header_bottom:+hd.bottom.toFixed(1)};}" % sel)
                print(out, info, top)
                el.screenshot(path=out)
            else:
                print(out, info)
                p.screenshot(path=out, full_page=full)
            ctx.close()
        b.close()
finally:
    srv.terminate()
