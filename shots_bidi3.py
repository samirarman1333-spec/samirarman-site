import subprocess, time
from playwright.sync_api import sync_playwright

srv = subprocess.Popen(['python3','-m','http.server','8834','--directory','docs'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='chrome', args=['--no-sandbox','--hide-scrollbars'])
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True,
                            device_scale_factor=2, has_touch=True)
        p = ctx.new_page()
        p.goto('http://127.0.0.1:8834/ar/request/', wait_until='load'); p.wait_for_timeout(600)
        # find the paragraph listing payment methods
        info = p.evaluate("""()=>{
          const out=[];
          document.querySelectorAll('p,li,div,td').forEach(e=>{
            const t=(e.textContent||'').trim();
            if(/TRC20|Skrill|Binance/.test(t) && t.length<160) out.push({tag:e.tagName, cls:e.className, text:t});
          });
          return out.slice(0,6);
        }""")
        for i in info:
            print(i)
        el = p.query_selector('.prose p:has-text("Skrill")') or p.query_selector('p:has-text("Skrill")')
        if el:
            el.scroll_into_view_if_needed(); p.wait_for_timeout(300)
            el.screenshot(path='/downloads/bd-pay-390.png')
        p.goto('http://127.0.0.1:8834/ar/ea/', wait_until='load'); p.wait_for_timeout(600)
        p.screenshot(path='/downloads/bd-eaindex-390.png', full_page=False)
        p.goto('http://127.0.0.1:8834/ar/strategies/', wait_until='load'); p.wait_for_timeout(600)
        p.screenshot(path='/downloads/bd-strat-390.png', full_page=False)
        ctx.close()
        b.close()
finally:
    srv.terminate()
