import io, ast

# ---------------------------------------------------------------- builder ---
p = 'build.py'
s = io.open(p, encoding='utf-8').read()

old_cover = '''    for rel_path in ('assets/img/cover/%s.webp' % slug, 'assets/img/plate/%s.webp' % slug):
        if os.path.exists(os.path.join(ROOT, 'docs', rel_path)):
            return rel_path
    return None'''
new_cover = '''    rel_path = 'assets/img/cover/%s.webp' % slug
    if os.path.exists(os.path.join(ROOT, 'docs', rel_path)):
        return rel_path
    return None'''
assert s.count(old_cover) == 1
s = s.replace(old_cover, new_cover)

old_video = '''    vid = VIDEOS.get(slug)
    video_html = ''
    if vid:
        play = {'en': 'Play the video', 'ar': 'شغّل الفيديو'}[lang]
        video_html = ('<div class="ea-video">\\n  <button class="video-facade" type="button" '
                      'data-video="%s" aria-label="%s: %s">\\n'
                      '    <img src="%s" alt="" width="1280" height="720" loading="lazy" decoding="async">\\n'
                      '    <span class="video-play" aria-hidden="true"></span>\\n'
                      '    <span class="video-label">%s</span>\\n  </button>\\n</div>'
                      % (vid, esc(play), esc(name), asset('assets/img/ea-video/%s.webp' % slug, depth), esc(play)))'''

new_video = '''    vid = VIDEOS.get(slug)
    video_html = ''
    if vid:
        play = {'en': 'Play the video', 'ar': 'شغّل الفيديو'}[lang]
        watch = {'en': 'Watch it on YouTube', 'ar': 'شاهده على يوتيوب'}[lang]
        poster = 'https://i.ytimg.com/vi/%s/maxresdefault.jpg' % vid
        poster_fallback = 'https://i.ytimg.com/vi/%s/hqdefault.jpg' % vid
        video_html = ('<div class="ea-video">\\n  <button class="video-facade" type="button" '
                      'data-video="%s" aria-label="%s: %s">\\n'
                      '    <img src="%s" alt="" width="1280" height="720" loading="lazy" decoding="async" '
                      'onerror="this.onerror=null;this.src=\\'%s\\'">\\n'
                      '    <span class="video-shade" aria-hidden="true"></span>\\n'
                      '    <span class="video-title">%s</span>\\n'
                      '    <span class="video-play" aria-hidden="true"></span>\\n'
                      '    <span class="video-label">%s</span>\\n  </button>\\n'
                      '  <p class="ea-video-alt"><a href="https://www.youtube.com/watch?v=%s" '
                      'target="_blank" rel="noopener noreferrer">%s →</a></p>\\n</div>'
                      % (vid, esc(play), esc(name), poster, poster_fallback, esc(name), esc(play), vid, esc(watch)))'''
assert s.count(old_video) == 1, s.count(old_video)
s = s.replace(old_video, new_video)
io.open(p, 'w', encoding='utf-8').write(s)
ast.parse(s)
print('builder patched')

# --------------------------------------------------------------------- css ---
css = '''
/* --- the four-things EA page ---------------------------------------------
   Cover, short description, the MQL5 link, the video. Nothing else.
   Every block below shares one column width, in both directions. */
.ea-one { padding-bottom: 80px; }
.ea-one .crumbs { margin: 28px 0 22px; }
.ea-cover { display: block; margin: 0 0 26px; }
.ea-cover img { display: block; width: 100%; height: auto; border-radius: var(--r-md);
  border: 1px solid var(--rule); }
.ea-h1 { font-family: var(--serif); font-weight: 400; font-size: var(--t-44); line-height: 1.04;
  letter-spacing: -.02em; margin: 0 0 18px; color: var(--ink); }
.ea-lede { font-family: var(--serif); font-size: var(--t-20); line-height: 1.5; color: var(--ink-2);
  margin: 0 0 26px; }
.ea-mql5 { margin: 0 0 34px; }
.ea-mql5 a { font-size: var(--t-15); letter-spacing: .01em; color: var(--ink);
  text-decoration: none; border-bottom: 1px solid var(--brass); padding-bottom: 2px; }
.ea-mql5 a:hover, .ea-mql5 a:focus-visible { color: var(--brass); }
.ea-video { margin: 0; }
.ea-one .video-facade { position: relative; display: block; width: 100%; aspect-ratio: 16 / 9;
  padding: 0; border: 0; border-radius: var(--r-md); overflow: hidden; background: #000;
  cursor: pointer; }
.ea-one .video-facade img { position: absolute; inset: 0; width: 100%; height: 100%;
  object-fit: cover; display: block; }
.ea-one .video-shade { position: absolute; inset: 0;
  background: linear-gradient(to top, rgba(0,0,0,.72), rgba(0,0,0,.12) 55%, rgba(0,0,0,.28)); }
.ea-one .video-title { position: absolute; inset-inline-start: 24px; bottom: 46px;
  font-family: var(--serif); font-size: var(--t-24); color: #fff; text-align: start; }
.ea-one .video-label { position: absolute; inset-inline-start: 24px; bottom: 20px;
  font-size: var(--t-12); letter-spacing: .08em; text-transform: uppercase; color: rgba(255,255,255,.86);
  text-align: start; }
.ea-one .video-play { position: absolute; right: 26px; top: 50%; transform: translateY(-50%);
  width: 74px; height: 74px; border-radius: 50%; background: rgba(255,255,255,.95);
  box-shadow: 0 10px 30px rgba(0,0,0,.4); }
.ea-one .video-play::after { content: ""; position: absolute; left: 29px; top: 24px;
  border-style: solid; border-width: 13px 0 13px 20px;
  border-color: transparent transparent transparent #14161a; }
.ea-one .video-frame { display: block; width: 100%; aspect-ratio: 16 / 9; border: 0;
  border-radius: var(--r-md); background: #000; }
.ea-video-alt { margin: 14px 0 0; }
.ea-video-alt a { font-size: var(--t-13); color: var(--ink-3); text-decoration: none;
  border-bottom: 1px solid var(--rule-strong); padding-bottom: 1px; }
.ea-video-alt a:hover, .ea-video-alt a:focus-visible { color: var(--brass); }

@media (max-width: 760px) {
  .ea-one { padding-bottom: 56px; }
  .ea-h1 { font-size: var(--t-29); }
  .ea-lede { font-size: var(--t-17); }
  .ea-one .video-title { inset-inline-start: 16px; bottom: 42px; font-size: var(--t-20); }
  .ea-one .video-label { inset-inline-start: 16px; bottom: 18px; }
  .ea-one .video-play { right: 16px; width: 56px; height: 56px; }
  .ea-one .video-play::after { left: 22px; top: 18px; border-width: 10px 0 10px 16px; }
}
'''

p = 'assets/design/pages/page.css'
s = io.open(p, encoding='utf-8').read()
marker = '\n/* --- the four-things EA page'
if marker in s:
    s = s[:s.index(marker)]
io.open(p, 'w', encoding='utf-8').write(s.rstrip('\n') + '\n' + css)
print('css rewritten')
