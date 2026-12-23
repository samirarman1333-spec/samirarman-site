import subprocess, time
from playwright.sync_api import sync_playwright

srv = subprocess.Popen(['python3', '-m', 'http.server', '8853', '--directory', 'docs'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='chrome', args=['--no-sandbox', '--hide-scrollbars'])
        ctx = b.new_context(viewport={'width': 1280, 'height': 900})
        p = ctx.new_page()
        p.goto('http://127.0.0.1:8853/ea/', wait_until='load')
        p.wait_for_timeout(500)
        # walk the page so lazy images get a chance, then wait for the network
        for i in range(0, 12000, 600):
            p.evaluate('window.scrollTo(0, %d)' % i)
            p.wait_for_timeout(120)
        p.wait_for_timeout(1200)
        info = p.evaluate("""()=>{
          const out=[];
          document.querySelectorAll('.plate-cover img').forEach((c,i)=>{
            out.push({i, src:c.getAttribute('src'), lazy:c.getAttribute('loading'),
                      nw:c.naturalWidth, complete:c.complete,
                      w:Math.round(c.getBoundingClientRect().width)});});
          return out;}""")
        bad = [x for x in info if not x['nw']]
        print('total covers', len(info), 'not loaded', len(bad))
        print('lazy attr values', set(x['lazy'] for x in info))
        for x in bad[:8]:
            print('MISSING', x)
        print('widths', sorted(set(x['w'] for x in info)))
        ctx.close()
        b.close()
finally:
    srv.terminate()
