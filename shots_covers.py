import subprocess, time
from playwright.sync_api import sync_playwright

srv = subprocess.Popen(['python3', '-m', 'http.server', '8851', '--directory', 'docs'],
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
            jobs = [
                ('/ea/hedging-forex-ea1/', 'cv-page-en'),
                ('/ar/ea/hedging-forex-ea1/', 'cv-page-ar'),
                ('/ea/gold-smart-ea-x2/', 'cv-white-en'),
                ('/ea/hedging-forex-ea4/', 'cv-white2-en'),
                ('/ea/the-king-hedging-forex/', 'cv-heavy-en'),
                ('/ea/', 'cv-grid-en'),
                ('/ar/ea/', 'cv-grid-ar'),
            ]
            for path, name in jobs:
                p.goto('http://127.0.0.1:8851' + path, wait_until='load')
                p.wait_for_timeout(700)
                info = p.evaluate("""()=>{
                  const c=document.querySelector('.ea-cover img');
                  const t=document.querySelector('.ea-plat .tag');
                  return {vw:innerWidth, sw:document.documentElement.scrollWidth,
                          cover: c?[c.naturalWidth, Math.round(c.getBoundingClientRect().width),
                                    getComputedStyle(c).mixBlendMode]:null,
                          tag: t?t.textContent:null,
                          cards: document.querySelectorAll('.plate-cover img').length,
                          blendCards: document.querySelectorAll('.plate-cover.blend img').length,
                          oldPlates: document.querySelectorAll('.plate:not(.plate-cover)').length};
                }""")
                print(name, tag, info)
                p.screenshot(path='/downloads/%s-%s.png' % (name, tag))
            ctx.close()
        b.close()
finally:
    srv.terminate()
