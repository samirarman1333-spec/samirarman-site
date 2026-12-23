import subprocess, time
from playwright.sync_api import sync_playwright

srv = subprocess.Popen(['python3', '-m', 'http.server', '8802', '--directory', 'docs'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='chrome', args=['--no-sandbox', '--hide-scrollbars'])
        shots = [
            ('/ea/smart-hedging-armor/', 1440, 1000, 'v5-ea-en-1440.png'),
            ('/ar/ea/smart-hedging-armor/', 1440, 1000, 'v5-ea-ar-1440.png'),
            ('/ea/smart-hedging-armor/', 390, 844, 'v5-ea-en-390.png'),
            ('/ar/ea/smart-hedging-armor/', 390, 844, 'v5-ea-ar-390.png'),
        ]
        for path, w, h, name in shots:
            ctx = b.new_context(viewport={'width': w, 'height': h}, is_mobile=(w < 500),
                                device_scale_factor=2 if w < 500 else 1, has_touch=(w < 500))
            p = ctx.new_page()
            p.goto('http://127.0.0.1:8802' + path, wait_until='load', timeout=30000)
            p.wait_for_timeout(500)
            info = p.evaluate("""()=>({title: document.title,
                sw: document.documentElement.scrollWidth, iw: innerWidth,
                cover: !!document.querySelector('.ea-cover img'),
                coverTarget: (document.querySelector('.ea-cover')||{}).target,
                coverRel: (document.querySelector('.ea-cover')||{}).rel,
                mql5: !!document.querySelector('.ea-mql5 a'),
                video: !!document.querySelector('.video-facade'),
                iframes: document.querySelectorAll('iframe').length,
                h1: (document.querySelector('.ea-h1')||{}).textContent,
                sections: document.querySelectorAll('section').length})""")
            print(path, w, info)
            p.screenshot(path='/downloads/' + name, full_page=True)
            ctx.close()

        # click the video facade and confirm a youtube-nocookie iframe appears
        ctx = b.new_context(viewport={'width': 1440, 'height': 1000})
        p = ctx.new_page()
        p.goto('http://127.0.0.1:8802/ea/smart-hedging-armor/', wait_until='load')
        p.click('.video-facade')
        p.wait_for_timeout(1200)
        print('after click:', p.evaluate("()=>({iframes: document.querySelectorAll('iframe').length, src: (document.querySelector('iframe')||{}).src})"))
        p.screenshot(path='/downloads/v5-ea-video-open.png')
        b.close()
finally:
    srv.terminate()
