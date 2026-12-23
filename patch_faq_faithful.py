import io, json, ast

p = 'data/site.json'
s = io.open(p, encoding='utf-8').read()

pairs = [
 # (old english answer, new english answer)
 ("Yes. Every EA I publish is on the MQL5 Market, where most can be tried in the Strategy Tester, and most can be rented by the month before you buy. I do not sell them anywhere else.",
  "Yes. Every EA on my MQL5 page can be tested in the Strategy Tester, and most can be rented by the month."),
 ("Source and compiled file, with a short note of what changed, and seven days of free fixes for anything wrong with the work I delivered. The finished file is yours, and I do not publish or share it.",
  "Source and compiled file, with a short note of what changed. Seven days of free fixes for anything wrong with my work; new features or unrelated problems are quoted separately."),
 ("نعم. كل مستشار أنشره على سوق MQL5، وأكثرها يمكن تجربته في Strategy Tester هناك، وأكثرها يمكن استئجاره شهريًا قبل الشراء. ولا أبيعها في أي مكان آخر.",
  "نعم. كل مستشار على صفحتي في MQL5 يمكن تجربته في Strategy Tester، وأكثرها يمكن استئجاره شهريًا."),
 ("ملف مصدري وملف مُجمَّع، مع ملاحظة قصيرة بما تغيّر، وسبعة أيام إصلاحات مجانية لأي خلل في العمل الذي سلّمته. والملف النهائي لك، ولا أنشره ولا أشاركه.",
  "ملف مصدري وملف مُجمَّع، مع ملاحظة قصيرة بما تغيّر. وسبعة أيام إصلاحات مجانية لأي خلل في عملي؛ والميزات الجديدة أو المشاكل غير المتعلقة به تُسعَّر بشكل منفصل."),
]
for old, new in pairs:
    assert s.count(old) == 1, old[:60]
    s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8').write(s)
json.loads(s)
print('site.json faq answers aligned to old site')
