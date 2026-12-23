import io, ast

p = 'build.py'
s = io.open(p, encoding='utf-8').read()
old = "PILOT_EA = {'smart-hedging-armor'}"
new = ("PILOT_EA = {'smart-hedging-armor'}\n"
       "# 'v2' is the sixteen-section page that is published; 'v4' is the four-things page,\n"
       "# built and held until the cover artwork lands.\n"
       "EA_SHAPE = 'v2'")
assert s.count(old) == 1
s = s.replace(old, new, 1)
io.open(p, 'w', encoding='utf-8').write(s)
ast.parse(s)
print('EA_SHAPE defined')
