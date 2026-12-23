import io, json, ast

p = 'build.py'
s = io.open(p, encoding='utf-8').read()
old = "    picks = [e for e in EAS if e['featured']]\n    by_family ="
new = ("    _by = {e['slug']: e for e in EAS}\n"
       "    picks = [_by[x] for x in FEATURED_ORDER if x in _by]\n    by_family =")
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8').write(s)
ast.parse(s)
print('catalogue picks = the ten')

p = 'data/site.json'
d = json.load(io.open(p, encoding='utf-8'))
d['catalogue']['picks_title'] = {'en': 'My expert advisors', 'ar': 'مستشاراتي'}
d['catalogue']['picks_note'] = {'en': 'Ten I would start with. The rest are grouped by what they actually do.',
                                'ar': 'عشرة أبدأ بها. والبقية مجموعة بحسب ما تفعله فعلًا.'}
io.open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
print('retitled')
