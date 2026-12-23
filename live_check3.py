import time
from playwright.sync_api import sync_playwright
BASE='https://samirarman1333-spec.github.io/samirarman-site-2'
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome',args=['--no-sandbox','--hide-scrollbars'])
    for path,name in (('/','livefaq-en-390.png'),('/ar/','livefaq-ar-390.png')):
        ctx=b.new_context(viewport={'width':390,'height':844},is_mobile=True,device_scale_factor=2,has_touch=True)
        p=ctx.new_page()
        p.goto(BASE+path,wait_until='load'); p.wait_for_timeout(600)
        q=p.evaluate("""()=>{
          const t=document.body.innerText;
          return {vw:innerWidth, sw:document.documentElement.scrollWidth,
            test:/Can I test an EA before buying|هل أستطيع تجربة المستشار قبل الشراء/.test(t),
            deliver:/How do you deliver|كيف تُسلّم العمل/.test(t),
            tester:/Strategy Tester/.test(t),
            quoted:/quoted separately|تُسعَّر بشكل منفصل/.test(t)};
        }""")
        print(name,q)
        el=p.query_selector('#questions')
        if el:
            el.scroll_into_view_if_needed(); p.wait_for_timeout(400)
        p.screenshot(path='/downloads/'+name)
        ctx.close()
    for path,name in (('/ea/smart-hedging-armor/','liveplay-en-390.png'),('/ar/ea/smart-hedging-armor/','liveplay-ar-390.png')):
        ctx=b.new_context(viewport={'width':390,'height':844},is_mobile=True,device_scale_factor=2,has_touch=True)
        p=ctx.new_page()
        p.goto(BASE+path,wait_until='load'); p.wait_for_timeout(600)
        p.evaluate("()=>document.querySelector('.ea-video').scrollIntoView({block:'center'})")
        p.wait_for_timeout(400)
        m=p.evaluate("""()=>{
          const v=document.querySelector('.ea-video'), btn=v.querySelector('.video-play');
          const a=v.getBoundingClientRect(), c=btn.getBoundingClientRect();
          return {vw:innerWidth, sw:document.documentElement.scrollWidth,
            cx_off:+((c.left+c.width/2)-(a.left+a.width/2)).toFixed(1),
            cy_off:+((c.top+c.height/2)-(a.top+a.height/2)).toFixed(1),
            w:+c.width.toFixed(1), h:+c.height.toFixed(1)};
        }""")
        print(name,m)
        p.screenshot(path='/downloads/'+name)
        ctx.close()
    b.close()
