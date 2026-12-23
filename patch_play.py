import io
p = 'assets/design/pages/page.css'
s = io.open(p, encoding='utf-8').read()
old = ".ea-one .video-play { position: absolute; inset: 0; margin: auto; width: 74px; height: 74px;"
new = (".ea-one .video-play { position: absolute; inset-inline-end: 26px; top: 50%; "
       "transform: translateY(-50%); width: 74px; height: 74px;")
assert s.count(old) == 1
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8').write(s)
print('play button moved to the inline-end side')
