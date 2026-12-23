from playwright.sync_api import sync_playwright
BASE='https://samirarman1333-spec.github.io/samirarman-site-2'
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome',args=['--no-sandbox','--hide-scrollbars'])
    for base in (BASE, 'http://127.0.0.1:8821'):
        pass
    ctx=b.new_context(viewport={'width':390,'height':844},is_mobile=True,device_scale_factor=2,has_touch=True)
    p=ctx.new_page()
    p.goto(BASE+'/ea/smart-hedging-armor/',wait_until='load'); p.wait_for_timeout(500)
    out=p.evaluate("""()=>{
      const v=document.querySelector('.ea-video'), btn=v.querySelector('.video-play');
      const cs=getComputedStyle(btn);
      const a=v.getBoundingClientRect(), c=btn.getBoundingClientRect();
      return {frame:{w:a.width,h:a.height,top:a.top},btn:{w:c.width,h:c.height,top:c.top,left:c.left},
        cs:{position:cs.position,top:cs.top,left:cs.left,right:cs.right,bottom:cs.bottom,
            transform:cs.transform,translate:cs.translate,margin:cs.margin,inset:cs.inset,
            height:cs.height,width:cs.width}};
    }""")
    print(out)
    b.close()
