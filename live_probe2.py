from playwright.sync_api import sync_playwright
BASE='https://samirarman1333-spec.github.io/samirarman-site-2'
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome',args=['--no-sandbox','--hide-scrollbars'])
    ctx=b.new_context(viewport={'width':390,'height':844},is_mobile=True,device_scale_factor=2,has_touch=True)
    p=ctx.new_page()
    p.goto(BASE+'/ea/smart-hedging-armor/',wait_until='load'); 
    p.wait_for_timeout(600)
    out=p.evaluate("""()=>{
      const v=document.querySelector('.ea-video');
      const f=v.querySelector('.video-frame');
      const img=f.querySelector('img');
      const cs=getComputedStyle(f), cv=getComputedStyle(v);
      const fb=f.getBoundingClientRect(), vb=v.getBoundingClientRect();
      return {container:{h:vb.height,w:vb.width,cs:{position:cv.position,display:cv.display,padding:cv.padding}},
        frame:{h:fb.height,w:fb.width,cs:{aspectRatio:cs.aspectRatio,height:cs.height,width:cs.width,display:cs.display,minHeight:cs.minHeight,padding:cs.padding,boxSizing:cs.boxSizing,objectFit:cs.objectFit}},
        img: img?{nat:[img.naturalWidth,img.naturalHeight],h:img.getBoundingClientRect().height,cs:{objectFit:getComputedStyle(img).objectFit,height:getComputedStyle(img).height,position:getComputedStyle(img).position}}:null,
        frameHTML: f.outerHTML.slice(0,300)};
    }""")
    print(out)
    b.close()
