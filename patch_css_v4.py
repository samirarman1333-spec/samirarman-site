import io

css = """

/* --- the four-things EA page ---------------------------------------------
   Cover, short description, the MQL5 link, the video. Nothing else. */
.ea-one { padding-bottom: 80px; }
.ea-one .crumbs { margin: 28px 0 22px; }
.ea-cover { display: block; margin: 0 0 26px; }
.ea-cover img { display: block; width: 100%; height: auto; border-radius: var(--r-md);
  border: 1px solid var(--rule); }
.ea-h1 { font-family: var(--serif); font-weight: 400; font-size: var(--t-44); line-height: 1.04;
  letter-spacing: -.02em; margin: 0 0 18px; color: var(--ink); }
.ea-lede { font-family: var(--serif); font-size: var(--t-20); line-height: 1.5; color: var(--ink-2);
  max-width: 62ch; margin: 0 0 26px; }
.ea-mql5 { margin: 0 0 34px; }
.ea-mql5 a { font-size: var(--t-15); letter-spacing: .01em; color: var(--ink);
  text-decoration: none; border-bottom: 1px solid var(--brass); padding-bottom: 2px; }
.ea-mql5 a:hover, .ea-mql5 a:focus-visible { color: var(--brass); }
.ea-video { margin: 0; }
.ea-one .video-facade { position: relative; display: block; width: 100%; padding: 0; border: 0;
  border-radius: var(--r-md); overflow: hidden; background: #000; cursor: pointer; }
.ea-one .video-facade img { display: block; width: 100%; height: auto; opacity: .92; }
.ea-one .video-play { position: absolute; inset: 0; margin: auto; width: 74px; height: 74px;
  border-radius: 50%; background: rgba(255,255,255,.94);
  box-shadow: 0 10px 30px rgba(0,0,0,.35); }
.ea-one .video-play::after { content: ""; position: absolute; left: 29px; top: 24px;
  border-style: solid; border-width: 13px 0 13px 20px; border-color: transparent transparent transparent #14161a; }
.ea-one .video-label { position: absolute; left: 0; right: 0; bottom: 0; padding: 16px 18px;
  font-size: var(--t-13); letter-spacing: .06em; text-transform: uppercase; color: #fff;
  background: linear-gradient(to top, rgba(0,0,0,.6), rgba(0,0,0,0)); text-align: start; }
.ea-one .video-frame { display: block; width: 100%; aspect-ratio: 16 / 9; border: 0;
  border-radius: var(--r-md); background: #000; }

@media (max-width: 760px) {
  .ea-one { padding-bottom: 56px; }
  .ea-h1 { font-size: var(--t-29); }
  .ea-lede { font-size: var(--t-17); }
  .ea-one .video-play { width: 58px; height: 58px; }
  .ea-one .video-play::after { left: 23px; top: 19px; border-width: 10px 0 10px 16px; }
}
"""

p = 'assets/design/pages/page.css'
s = io.open(p, encoding='utf-8').read()
if '.ea-one' not in s:
    io.open(p, 'a', encoding='utf-8').write(css)
    print('appended to page.css')
else:
    print('already present')
