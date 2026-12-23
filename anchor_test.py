import subprocess, time
from playwright.sync_api import sync_playwright

srv = subprocess.Popen(['python3','-m','http.server','8832','--directory','docs'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='chrome', args=['--no-sandbox','--hide-scrollbars'])
        for w, mob, tag in ((390, True, '390'), (1280, False, '1280')):
            kw = dict(viewport={'width': w, 'height': 844 if mob else 900})
            if mob:
                kw.update(is_mobile=True, device_scale_factor=2, has_touch=True)
            ctx = b.new_context(**kw)
            p = ctx.new_page()
            for anchor in ('questions', 'prices', 'eas', 'contact'):
                p.goto('http://127.0.0.1:8832/ar/#%s' % anchor, wait_until='load')
                p.wait_for_timeout(800)
                m = p.evaluate("""(a)=>{
                  const e=document.getElementById(a);
                  const r=e.getBoundingClientRect();
                  const hd=document.querySelector('.site-head').getBoundingClientRect();
                  const h=e.querySelector('h2, h3');
                  const hr=h?h.getBoundingClientRect():null;
                  return {id:a, section_top:+r.top.toFixed(1), header_bottom:+hd.bottom.toFixed(1),
                          heading_top: hr? +hr.top.toFixed(1):null, hidden: hr? hr.top < hd.bottom : null};
                }""", anchor)
                print(tag, m)
                if anchor == 'questions':
                    p.screenshot(path='/downloads/ar%s-anchor-faq.png' % tag)
            ctx.close()
        b.close()
finally:
    srv.terminate()
