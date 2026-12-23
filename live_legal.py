import time
from playwright.sync_api import sync_playwright

BASE = 'https://samirarman1333-spec.github.io/samirarman-site-2'
LEGAL = ['privacy', 'terms', 'refund', 'risk']

with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', args=['--no-sandbox', '--hide-scrollbars'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True,
                        device_scale_factor=2, has_touch=True)
    p = ctx.new_page()
    for slug in LEGAL:
        for prefix in ('/', '/ar/'):
            url = BASE + prefix + slug + '/'
            r = p.goto(url, wait_until='load')
            p.wait_for_timeout(300)
            info = p.evaluate("""()=>({vw:innerWidth, sw:document.documentElement.scrollWidth,
                h1: (document.querySelector('.h1')||{}).textContent,
                foot: [...document.querySelectorAll('.foot-legal a')].map(a=>a.getAttribute('href')),
                body: document.querySelectorAll('.legal p').length})""")
            print(prefix + slug, r.status, info)
    # footer links resolve from a deep page too
    p.goto(BASE + '/ea/forex-safety/', wait_until='load')
    p.wait_for_timeout(300)
    print('deep footer', p.evaluate("()=>[...document.querySelectorAll('.foot-legal a')].map(a=>a.href)"))
    # sitemap
    p.goto(BASE + '/sitemap.xml', wait_until='load')
    txt = p.content()
    print('sitemap legal hits', sum(txt.count('/%s/' % s) for s in LEGAL))
    # catalogue plates
    p.goto(BASE + '/ea/', wait_until='load')
    p.wait_for_timeout(500)
    print('plates', p.evaluate("""()=>['forex-safety','golden-gap-zone-recovery'].map(s=>{
        const i=document.querySelector('a[href$="/ea/'+s+'/"] img');
        return {s, src:i&&i.currentSrc.split('/').pop(), nat:i?[i.naturalWidth,i.naturalHeight]:null};})"""))
    ctx.close()
    b.close()
