import io, ast

p = 'build.py'
s = io.open(p, encoding='utf-8').read()

old = "(build_ea_v4 if ea['slug'] in EAS_SHORT else build_ea_v2)"
new = "(build_ea_v4 if (EA_SHAPE == 'v4' and ea['slug'] in EAS_SHORT) else build_ea_v2)"
assert s.count(old) == 1
s = s.replace(old, new)

if 'EA_SHAPE' not in s.split('def build_ea_v4')[0]:
    anchor = "PILOT_EA = {'smart-hedging-armor'}"
    s = s.replace(anchor, anchor + "\n# 'v2' is the sixteen-section page that is published; 'v4' is the four-things page\n# built and held until the cover artwork lands.\nEA_SHAPE = 'v2'")

io.open(p, 'w', encoding='utf-8').write(s)
ast.parse(s)
print('EA_SHAPE added, set to v2 so the generator matches what is published')
