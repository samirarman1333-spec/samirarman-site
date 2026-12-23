import io, json, ast

# ---------------------------------------------------------------- the FAQ
p = 'data/site.json'
d = json.load(io.open(p, encoding='utf-8'))
items = d['questions']['items']
have = {q['q']['en'] for q in items}

test_q = {
    'q': {'en': 'Can I test an EA before buying?',
          'ar': 'هل أستطيع تجربة المستشار قبل الشراء؟'},
    'a': {'en': ('Yes. Every EA I publish is on the MQL5 Market, where most can be tried in the Strategy '
                 'Tester, and most can be rented by the month before you buy. I do not sell them anywhere else.'),
          'ar': ('نعم. كل مستشار أنشره على سوق MQL5، وأكثرها يمكن تجربته في Strategy Tester هناك، وأكثرها '
                 'يمكن استئجاره شهريًا قبل الشراء. ولا أبيعها في أي مكان آخر.')},
}
deliver_q = {
    'q': {'en': 'How do you deliver?', 'ar': 'كيف تُسلّم العمل؟'},
    'a': {'en': ('Source and compiled file, with a short note of what changed, and seven days of free fixes for '
                 'anything wrong with the work I delivered. The finished file is yours, and I do not publish or '
                 'share it.'),
          'ar': ('ملف مصدري وملف مُجمَّع، مع ملاحظة قصيرة بما تغيّر، وسبعة أيام إصلاحات مجانية لأي خلل في '
                 'العمل الذي سلّمته. والملف النهائي لك، ولا أنشره ولا أشاركه.')},
}

if 'Can I test an EA before buying?' not in have:
    idx = next(i for i, q in enumerate(items) if q['q']['en'].startswith('Can you guarantee'))
    items.insert(idx + 1, test_q)
if 'How do you deliver?' not in have:
    idx = next(i for i, q in enumerate(items) if q['q']['en'].startswith('What do you need to start'))
    items.insert(idx + 1, deliver_q)
io.open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
print('faq now:', [q['q']['en'] for q in items])

# ------------------------------------------------------- the play button
p = 'assets/design/pages/page.css'
c = io.open(p, encoding='utf-8').read()

old_base = """.ea-one .video-play { position: absolute; inset-inline-end: 26px; top: 50%; transform: translateY(-50%);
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
print('play button centred in both directions')
