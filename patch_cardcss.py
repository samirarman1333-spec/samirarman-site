import io, shutil

p = 'assets/css/site.css'
s = io.open(p, encoding='utf-8').read()

old = """.plate.plate-cover { background: var(--paper); }
.plate.plate-cover::after { display: none; }
.plate.plate-cover img { width: 100%; height: 100%; object-fit: contain; padding: 20px; }"""
new = """.plate.plate-cover { background: var(--paper); aspect-ratio: 1 / 1; }
.plate.plate-cover::after { display: none; }
/* an 800x800 cover in a square box: fills it exactly, nothing cropped */
.plate.plate-cover img { width: 100%; height: 100%; object-fit: cover; padding: 0; }"""
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8').write(s)
shutil.copyfile(p, 'docs/assets/css/site.css')
print('css patched and copied into docs')
