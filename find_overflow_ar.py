import subprocess, time
from playwright.sync_api import sync_playwright

srv = subprocess.Popen(['python3', '-m', 'http.server', '8810', '--directory', 'docs'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='chrome', args=['--no-sandbox', '--hide-scrollbars'])
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True,
                            device_scale_factor=2, has_touch=True)
        p = ctx.new_page()
        p.goto('http://127.0.0.1:8810/ar/ea/smart-hedging-armor/', wait_until='load')
        p.wait_for_timeout(500)
        out = p.evaluate("""()=>{
          const res = [];
          document.querySelectorAll('*').forEach(el => {
            const b = el.getBoundingClientRect();
            if (b.width === 0) return;
            if (b.right > 392 || b.left < -2) {
              res.push({tag: el.tagName, cls: (el.className||'').toString().slice(0,40),
                        left: Math.round(b.left), right: Math.round(b.right), w: Math.round(b.width)});
            }
          });
          return {vw: innerWidth, docW: document.documentElement.scrollWidth, over: res.slice(0, 12)};
        }""")
        print(out)
        b.close()
finally:
    srv.terminate()
