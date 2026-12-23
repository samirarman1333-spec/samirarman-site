from playwright.sync_api import sync_playwright

BASE = 'https://samirarman1333-spec.github.io/samirarman-site-2'

with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', args=['--no-sandbox', '--hide-scrollbars'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True,
                        device_scale_factor=2, has_touch=True)
    p = ctx.new_page()
    p.goto(BASE + '/ea/', wait_until='load')
    p.wait_for_timeout(600)
    for slug in ('forex-safety', 'golden-gap-zone-recovery'):
        el = p.query_selector('a[href$="/ea/%s/"] img' % slug)
        el.scroll_into_view_if_needed()
        p.wait_for_timeout(900)
        print(slug, el.evaluate("e=>({src:(e.currentSrc||e.src).split('/').pop(), nat:[e.naturalWidth,e.naturalHeight]})"))
        card = el.evaluate_handle("e=>e.closest('a')")
        card.screenshot(path='/downloads/liveplate-%s-390.png' % slug)
    # asset sizes as served
    for slug in ('forex-safety', 'golden-gap-zone-recovery'):
        r = p.request.get(BASE + '/assets/img/plate/%s.webp' % slug)
        print(slug, r.status, r.headers.get('content-length'), r.headers.get('content-type'))
    ctx.close()
    b.close()
