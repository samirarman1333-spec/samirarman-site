import subprocess, time
from playwright.sync_api import sync_playwright

srv = subprocess.Popen(['python3', '-m', 'http.server', '8811', '--directory', 'docs'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='chrome', args=['--no-sandbox', '--hide-scrollbars'])
        for path in ('/ar/ea/smart-hedging-armor/', '/ea/smart-hedging-armor/', '/ar/index.html'):
            ctx = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True,
                                device_scale_factor=2, has_touch=True)
            p = ctx.new_page()
            p.goto('http://127.0.0.1:8811' + path, wait_until='load')
            p.wait_for_timeout(400)
            out = p.evaluate("""()=>{
              const box = el => { if(!el) return null; const b = el.getBoundingClientRect();
                return [Math.round(b.left), Math.round(b.right), Math.round(b.width)]; };
              const f = document.querySelector('.site-foot .wrap');
              const fc = document.querySelector('.foot-contact');
              return {vw: innerWidth, foot: box(f), contact: box(fc),
                      dir: getComputedStyle(document.body).direction,
                      display: f ? getComputedStyle(f).display : null,
                      wrap: f ? getComputedStyle(f).flexWrap : null};
            }""")
            print(path, out)
            ctx.close()
        b.close()
finally:
    srv.terminate()
