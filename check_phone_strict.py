import subprocess, time, glob
from playwright.sync_api import sync_playwright

srv = subprocess.Popen(['python3', '-m', 'http.server', '8812', '--directory', 'docs'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
paths = ['/index.html', '/ar/index.html', '/ea/index.html', '/ar/ea/index.html', '/request/index.html',
         '/ar/request/index.html', '/strategies/index.html', '/ar/strategies/index.html']
for f in sorted(glob.glob('docs/ea/*/index.html')) + sorted(glob.glob('docs/ar/ea/*/index.html')):
    paths.append('/' + f[len('docs/'):].replace('/index.html', '/'))
for slug in ('privacy', 'terms', 'refund', 'risk'):
    paths += ['/%s/' % slug, '/ar/%s/' % slug]
bad = []
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='chrome', args=['--no-sandbox', '--hide-scrollbars'])
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True,
                            device_scale_factor=2, has_touch=True)
        p = ctx.new_page()
        for path in paths:
            p.goto('http://127.0.0.1:8812' + path, wait_until='load', timeout=30000)
            w = p.evaluate("()=>({vw: innerWidth, sw: document.documentElement.scrollWidth})")
            if w['vw'] != 390 or w['sw'] > 390:
                bad.append((path, w))
        b.close()
finally:
    srv.terminate()
print('checked', len(paths), 'pages at a 390 viewport')
print('pages that widen the viewport or overflow:', bad)
