import subprocess, time, glob, os
from playwright.sync_api import sync_playwright

srv = subprocess.Popen(['python3', '-m', 'http.server', '8803', '--directory', 'docs'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
paths = []
for f in sorted(glob.glob('docs/ea/*/index.html')) + sorted(glob.glob('docs/ar/ea/*/index.html')):
    paths.append('/' + f[len('docs/'):].replace('/index.html', '/'))
bad = []
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='chrome', args=['--no-sandbox', '--hide-scrollbars'])
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True,
                            device_scale_factor=2, has_touch=True)
        p = ctx.new_page()
        for path in paths:
            p.goto('http://127.0.0.1:8803' + path, wait_until='load', timeout=30000)
            w = p.evaluate("()=>({sw:document.documentElement.scrollWidth, iw:innerWidth})")
            if w['sw'] > w['iw']:
                bad.append((path, w))
        b.close()
finally:
    srv.terminate()
print('checked', len(paths), 'pages at 390')
print('overflow:', bad)
