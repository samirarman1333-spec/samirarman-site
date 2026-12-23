from playwright.sync_api import sync_playwright

BASE = 'https://samirarman1333-spec.github.io/samirarman-site-2'

with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', args=['--no-sandbox', '--hide-scrollbars'])
    ctx = b.new_context(viewport={'width': 1280, 'height': 1400}, device_scale_factor=1)
    p = ctx.new_page()
    for path, name in (('/ea/', 'live-grid-en'), ('/ar/ea/', 'live-grid-ar'),
                       ('/ea/hedging-forex-ea1/', 'live-page-en'), ('/ar/ea/hedging-forex-ea1/', 'live-page-ar')):
        p.goto(BASE + path, wait_until='load')
        p.evaluate("document.querySelectorAll('img').forEach(i=>i.loading='eager')")
        p.wait_for_timeout(2200)
        p.evaluate('window.scrollTo(0, 0)')
        p.wait_for_timeout(400)
        if 'grid' in name:
            p.evaluate('window.scrollTo(0, 430)')
            p.wait_for_timeout(1500)
            p.evaluate('window.scrollTo(0, 430)')
            p.wait_for_timeout(800)
        p.screenshot(path='/downloads/%s-1280.png' % name)
        print(name, p.evaluate("""()=>{const c=document.querySelectorAll('.plate-cover img');
          let n=0;c.forEach(i=>{if(i.complete&&i.naturalWidth>0)n++;});
          return {covers:c.length,loaded:n,sw:document.documentElement.scrollWidth};}"""))
    ctx.close()
    b.close()
print('done')
