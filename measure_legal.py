import subprocess, time
from playwright.sync_api import sync_playwright

srv = subprocess.Popen(['python3', '-m', 'http.server', '8842', '--directory', 'docs'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='chrome', args=['--no-sandbox', '--hide-scrollbars'])
        ctx = b.new_context(viewport={'width': 1280, 'height': 900})
        p = ctx.new_page()
        for path in ('/strategies/hedging-basket/', '/privacy/', '/terms/', '/request/'):
            p.goto('http://127.0.0.1:8842' + path, wait_until='load')
            p.wait_for_timeout(400)
            m = p.evaluate("""()=>{
              const q=s=>document.querySelector(s);
              const r=e=>e?Math.round(e.getBoundingClientRect().left):null;
              const w=e=>e?Math.round(e.getBoundingClientRect().width):null;
              return {h1:r(q('.h1')), h1w:w(q('.h1')), stand:r(q('.standfirst')),
                      body:r(q('.prose')||q('.legal')||q('.req-body')), bodyw:w(q('.prose')||q('.legal')||q('.req-body')),
                      wrap:r(q('.wrap')), wrapw:w(q('.wrap'))};
            }""")
            print(path, m)
        ctx.close()
        b.close()
finally:
    srv.terminate()
