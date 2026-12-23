import subprocess, time
from playwright.sync_api import sync_playwright

srv = subprocess.Popen(['python3', '-m', 'http.server', '8809', '--directory', 'docs'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='chrome', args=['--no-sandbox', '--hide-scrollbars'])
        for path in ('/ar/ea/smart-hedging-armor/', '/ea/smart-hedging-armor/'):
            ctx = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True,
                                device_scale_factor=2, has_touch=True)
            p = ctx.new_page()
            p.goto('http://127.0.0.1:8809' + path, wait_until='load')
            p.wait_for_timeout(500)
            info = p.evaluate("""()=>{
              const r = el => { if (!el) return null; const b = el.getBoundingClientRect();
                return [Math.round(b.left), Math.round(b.right), Math.round(b.width)]; };
              return {
                vw: innerWidth, sw: document.documentElement.scrollWidth,
                body: r(document.body), wrap: r(document.querySelector('.wrap')),
                one: r(document.querySelector('.ea-one')),
                lede: r(document.querySelector('.ea-lede')),
                video: r(document.querySelector('.ea-video')),
                foot: r(document.querySelector('.site-foot')),
                dir: getComputedStyle(document.body).direction,
              };}""")
            print(path, info)
            ctx.close()
        b.close()
finally:
    srv.terminate()
