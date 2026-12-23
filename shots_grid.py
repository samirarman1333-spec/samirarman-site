import subprocess, time
from playwright.sync_api import sync_playwright

srv = subprocess.Popen(['python3', '-m', 'http.server', '8852', '--directory', 'docs'],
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
            for path, name in (('/ea/', 'grid-en'), ('/ar/ea/', 'grid-ar')):
                p.goto('http://127.0.0.1:8852' + path, wait_until='load')
                p.evaluate("document.querySelectorAll('img').forEach(i=>i.loading='eager')")
                p.wait_for_function("Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0)", timeout=15000)
                p.wait_for_timeout(400)
                el = p.query_selector('#grid') or p.query_selector('.cards') or p.query_selector('main')
                el.screenshot(path='/downloads/cvgrid-%s-%s.png' % (name, tag))
                print(name, tag, p.evaluate("""()=>{
                  const c=document.querySelectorAll('.plate-cover img');
                  const t=document.querySelectorAll('.card .tag, .plate .tag');
                  return {covers:c.length, tags:t.length, sw:document.documentElement.scrollWidth};}"""))
            ctx.close()
        b.close()
finally:
    srv.terminate()
