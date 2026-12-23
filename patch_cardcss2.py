import io

p = 'assets/css/site.css'
s = io.open(p, encoding='utf-8').read()

old = """/* an 800x800 cover in a square box: fills it exactly, nothing cropped */
.plate.plate-cover img { width: 100%; height: 100%; object-fit: cover; padding: 0; }"""
new = """/* an 800x800 cover in a square box: fills it exactly, nothing cropped */
.plate.plate-cover img { width: 100%; height: 100%; object-fit: cover; padding: 0; }
/* every card media box is square, so a row of cards lines up whatever it holds;
   the one card still on an old plate is cropped to the same square */
.card .plate { aspect-ratio: 1 / 1; }"""
assert s.count(old) == 1
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8').write(s)
print('ok')
