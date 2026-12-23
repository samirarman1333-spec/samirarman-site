import io

p = 'assets/design/pages/page.css'
c = io.open(p, encoding='utf-8').read()

old_base = """.ea-one .video-play { position: absolute; right: 26px; top: 50%; transform: translateY(-50%);
  width: 74px; height: 74px; border-radius: 50%; background: rgba(255,255,255,.95);
  box-shadow: 0 10px 30px rgba(0,0,0,.4); }"""
new_base = """.ea-one .video-play { position: absolute; left: 50%; top: 50%; right: auto; bottom: auto;
  transform: translate(-50%, -50%); width: 74px; height: 74px; border-radius: 50%;
  background: rgba(255,255,255,.95); box-shadow: 0 10px 30px rgba(0,0,0,.4); }"""
assert c.count(old_base) == 1
c = c.replace(old_base, new_base)

old_phone = "  .ea-one .video-play { right: 16px; width: 56px; height: 56px; }"
new_phone = "  .ea-one .video-play { left: 50%; right: auto; width: 56px; height: 56px; }"
assert c.count(old_phone) == 1
c = c.replace(old_phone, new_phone)

io.open(p, 'w', encoding='utf-8').write(c)
print('play button centred horizontally and vertically, both breakpoints')
