import subprocess, time, json
from playwright.sync_api import sync_playwright

srv = subprocess.Popen(['python3', '-m', 'http.server', '8856', '--directory', 'docs'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='chrome', args=['--no-sandbox'])
        ctx = b.new_context(viewport={'width': 1280, 'height': 900})
        p = ctx.new_page()
        p.goto('http://127.0.0.1:8856/ea/', wait_until='load')
        p.wait_for_timeout(1200)
        out = p.evaluate("""()=>{
          const rows=[];
          document.querySelectorAll('.card').forEach((c,i)=>{
            if(i>2 && !(i>9 && i<13)) return;
            const pl=c.querySelector('.plate'); const im=c.querySelector('.plate img');
            if(!pl||!im) return;
            const cs=getComputedStyle(im), ps=getComputedStyle(pl);
            rows.push({i, cls:c.className, plateW:Math.round(pl.getBoundingClientRect().width),
              plateH:Math.round(pl.getBoundingClientRect().height),
              ar:ps.aspectRatio, fit:cs.objectFit, pad:cs.padding,
              nat:[im.naturalWidth,im.naturalHeight]});
          });
          return rows;}""")
        for r in out:
            print(r)
        ctx.close()
        b.close()
finally:
    srv.terminate()
