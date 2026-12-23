from playwright.sync_api import sync_playwright
BASE='https://samirarman1333-spec.github.io/samirarman-site-2'
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome',args=['--no-sandbox','--hide-scrollbars'])
    for path,name in (('/ea/smart-hedging-armor/','liveplay2-en-390.png'),
                      ('/ar/ea/smart-hedging-armor/','liveplay2-ar-390.png')):
        ctx=b.new_context(viewport={'width':390,'height':844},is_mobile=True,device_scale_factor=2,has_touch=True)
        p=ctx.new_page()
        p.goto(BASE+path,wait_until='load'); p.wait_for_timeout(700)
        m=p.evaluate("""()=>{
          const f=document.querySelector('.video-facade'), btn=f.querySelector('.video-play');
          const a=f.getBoundingClientRect(), c=btn.getBoundingClientRect();
          return {vw:innerWidth, sw:document.documentElement.scrollWidth,
            facade:{w:+a.width.toFixed(1),h:+a.height.toFixed(1)},
            play:{w:+c.width.toFixed(1),h:+c.height.toFixed(1)},
            cx_off:+((c.left+c.width/2)-(a.left+a.width/2)).toFixed(1),
            cy_off:+((c.top+c.height/2)-(a.top+a.height/2)).toFixed(1)};
        }""")
        print(name,m)
        f=p.query_selector('.video-facade')
        f.scroll_into_view_if_needed(); p.wait_for_timeout(500)
        f.screenshot(path='/downloads/'+name)
        ctx.close()
    b.close()
