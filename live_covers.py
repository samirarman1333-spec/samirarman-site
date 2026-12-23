import time, sys
import urllib.request
from playwright.sync_api import sync_playwright

BASE = 'https://samirarman1333-spec.github.io/samirarman-site-2'
asset = BASE + '/assets/img/cover/hedging-forex-ea1.webp'
for i in range(30):
    try:
        r = urllib.request.urlopen(asset, timeout=10)
        if r.status == 200:
            print('asset live after', i * 5, 's')
            break
    except Exception as e:
        pass
    time.sleep(5)
else:
    print('asset not live yet')
    sys.exit(1)

with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', args=['--no-sandbox', '--hide-scrollbars'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True,
                        device_scale_factor=2, has_touch=True)
    p = ctx.new_page()
    for path, name in (('/ea/hedging-forex-ea1/', 'live-page-en'),
                       ('/ar/ea/hedging-forex-ea1/', 'live-page-ar'),
                       ('/ea/forex-safety/', 'live-fs-en'),
                       ('/ea/gold-smart-ea-x2/', 'live-white-en')):
        p.goto(BASE + path, wait_until='load')
        p.wait_for_timeout(1200)
        print(name, p.evaluate("""()=>{const c=document.querySelector('.ea-cover img');
          const t=document.querySelector('.ea-plat .tag');
          return {cover:c?[c.naturalWidth,c.complete,getComputedStyle(c).mixBlendMode]:null,
                  tag:t?t.textContent:null, sw:document.documentElement.scrollWidth};}"""))
        p.screenshot(path='/downloads/%s.png' % name)
    # catalogue: scroll to the picks row on the live site
    p.goto(BASE + '/ea/', wait_until='load')
    p.wait_for_timeout(800)
    p.evaluate("document.querySelectorAll('img').forEach(i=>i.loading='eager')")
    p.wait_for_timeout(2500)
    print('live grid', p.evaluate("""()=>{const c=document.querySelectorAll('.plate-cover img');
      let loaded=0; c.forEach(i=>{if(i.complete&&i.naturalWidth>0)loaded++;});
      return {covers:c.length, loaded:loaded, sw:document.documentElement.scrollWidth};}"""))
    p.evaluate('window.scrollTo(0, 520)')
    p.wait_for_timeout(1200)
    p.screenshot(path='/downloads/live-grid-en-390.png')
    p.goto(BASE + '/ar/ea/', wait_until='load')
    p.wait_for_timeout(800)
    p.evaluate("document.querySelectorAll('img').forEach(i=>i.loading='eager')")
    p.wait_for_timeout(2500)
    p.evaluate('window.scrollTo(0, 520)')
    p.wait_for_timeout(1200)
    p.screenshot(path='/downloads/live-grid-ar-390.png')
    ctx.close()
    b.close()
print('done')
