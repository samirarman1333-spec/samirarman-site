import io

# ---------------------------------------------------------------- page.css
p = 'assets/design/pages/page.css'
s = io.open(p, encoding='utf-8').read()
anchor = "/* --- legal pages ------------------------------------------------------ */"
assert s.count(anchor) == 1
add = """/* --- EA cover --------------------------------------------------------- */
/* The MQL5 logo, centred, floating on the page's own ground: no frame, no
   border, no panel, no fill. */
.ea-cover { display: flex; justify-content: center; margin: 0 0 18px; }
.ea-cover a { display: block; line-height: 0; }
.ea-cover img { display: block; width: auto; height: auto; max-width: min(100%, 720px);
  border: 0; border-radius: 0; }
/* a logo drawn on white would read as a lighter rectangle on the paper */
.ea-cover--blend img { mix-blend-mode: multiply; }
.ea-plat { display: flex; justify-content: center; margin: 0 0 14px; }

/* the same tag object the catalogue cards use, so the badge is one thing */
.tag { font-family: var(--mono); font-size: 10px; letter-spacing: .12em; text-transform: uppercase;
  color: var(--green-deep); background: var(--green-wash); border-radius: 4px; padding: 3px 6px;
  line-height: 1.3; }
.tag-mt5 { color: #7a5713; background: var(--brass-tint); }
[dir="rtl"] .tag { letter-spacing: 0; }

"""
s = s.replace(anchor, add + anchor)
io.open(p, 'w', encoding='utf-8').write(s)

# ---------------------------------------------------------------- site.css
p = 'assets/css/site.css'
s = io.open(p, encoding='utf-8').read()
anchor = ".plate.is-cover { padding: 0; aspect-ratio: 16 / 9; }"
assert s.count(anchor) == 1
add = anchor + """
/* a card that shows the MQL5 logo instead of a plate: same ground as the page,
   the logo centred and whole, nothing cropped */
.plate.plate-cover { background: var(--paper); }
.plate.plate-cover::after { display: none; }
.plate.plate-cover img { width: 100%; height: 100%; object-fit: contain; padding: 20px; }
.plate.plate-cover.blend img { mix-blend-mode: multiply; }"""
s = s.replace(anchor, add)
io.open(p, 'w', encoding='utf-8').write(s)
print('css in place')
