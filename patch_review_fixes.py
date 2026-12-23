import io, json, ast, re

# ============================ data/site.json ================================
p = 'data/site.json'
s = io.open(p, encoding='utf-8').read()

reps = [
    # 1. the privacy contradiction
    ('"en": "Open source in, open source out",     "ar": "مفتوح المصدر دخولًا وخروجًا"',
     '"en": "Full source in, full source out",     "ar": "الكود كاملًا دخولًا وخروجًا"'),
    ('"en": "Either direction, open source in and open source out",      "ar": "في أي اتجاه، مفتوح المصدر دخولًا وخروجًا"',
     '"en": "Either direction, full source in and full source out",      "ar": "في أي اتجاه، الكود كاملًا دخولًا وخروجًا"'),
    ('"en": "In MQL4 or MQL5, from your specification, delivered open source",      "ar": "بـ MQL4 أو MQL5، من مواصفاتك، ويُسلّم مفتوح المصدر"',
     '"en": "In MQL4 or MQL5, from your specification, delivered as full source that stays yours",      "ar": "بـ MQL4 أو MQL5، من مواصفاتك، ويُسلَّم كودًا كاملًا يبقى لك"'),
    ('You get the source code, so the finished file is yours and it stays open source.',
     'You get the source code, so the finished file is yours.'),
    ('تستلم الكود المصدري، فالملف النهائي ملكك ويبقى مفتوح المصدر.',
     'تستلم الكود المصدري، فالملف النهائي ملكك.'),
    ('"en": "On an existing open-source file of yours",      "ar": "على ملف مفتوح المصدر تملكه"',
     '"en": "On an existing source file of yours",      "ar": "على ملف مصدري تملكه"'),
    ('أعمل على كودك، لذا يجب أن يكون مفتوح المصدر.',
     'أعمل على ملفك المصدري.'),

    # 3. MQL4 and MT5 -> MQL4 and MQL5
    ('A conversion between MQL4 and MT5', 'A conversion between MQL4 and MQL5'),
    ('تحويل بين MQL4 و MT5', 'تحويل بين MQL4 و MQL5'),

    # 4. the payment threshold
    ('Payment is up front: the full amount under US$100, and half up front with half on delivery above that. I send the payment details in my reply.',
     'Payment is up front: the full amount under US$100, and 50% up front and 50% on delivery for US$100 and above. I send the payment details in my reply.'),
    ('الدفع مقدّمًا: المبلغ كاملًا إن كان أقل من 100 دولار أمريكي، ونصفه مقدمًا ونصفه عند التسليم إن زاد. وأرسل تفاصيل الدفع في ردي.',
     'الدفع مقدّمًا: المبلغ كاملًا إن كان أقل من 100 دولار أمريكي، و50% مقدمًا و50% عند التسليم عند 100 دولار أمريكي فأكثر. وأرسل تفاصيل الدفع في ردي.'),
    ('The terms are in the price table above: the full amount under US$100, half up front and half on delivery above that.',
     'The terms are in the price table above: the full amount under US$100, and 50% up front and 50% on delivery for US$100 and above.'),
    ('الشروط في جدول الأسعار أعلاه: المبلغ كاملًا إن كان أقل من 100 دولار أمريكي، ونصفه مقدمًا ونصفه عند التسليم إن زاد.',
     'الشروط في جدول الأسعار أعلاه: المبلغ كاملًا إن كان أقل من 100 دولار أمريكي، و50% مقدمًا و50% عند التسليم عند 100 دولار أمريكي فأكثر.'),

    # 2. the heading over four items
    ('"en": "Three kinds of work, on your own open-source code.",    "ar": "ثلاثة أنواع من العمل، على كودك المفتوح المصدر."',
     '"en": "Four ways I can help with your trading tools.",    "ar": "أربع طرق أساعدك بها في أدوات تداولك."'),

    # 6. thirty-five -> 35+
    ('"en": "Thirty-five expert advisors, one catalogue.",    "ar": "خمسة وثلاثون مستشارًا خبيرًا في كتالوج واحد."',
     '"en": "35+ expert advisors, one catalogue.",    "ar": "أكثر من 35 مستشارًا خبيرًا في كتالوج واحد."'),
    ('Try a shorter word, or clear the filter to see all thirty-five.',
     'Try a shorter word, or clear the filter to see all of them.'),
    ('جرّب كلمة أقصر، أو أزل التصفية لعرض الخمسة والثلاثين.',
     'جرّب كلمة أقصر، أو أزل التصفية لعرضها كلها.'),
    ('I have published thirty-five expert advisors on the MQL5 Market',
     'I have published 35+ expert advisors on the MQL5 Market'),
    ('نشرت خمسة وثلاثين مستشارًا خبيرًا', 'نشرت أكثر من 35 مستشارًا خبيرًا'),
]

for old, new in reps:
    n = s.count(old)
    if n == 0:
        print('MISS:', old[:70])
    s = s.replace(old, new)

io.open(p, 'w', encoding='utf-8').write(s)
json.load(io.open(p, encoding='utf-8'))
print('site.json written')

# ================================ build.py ==================================
p = 'build.py'
b = io.open(p, encoding='utf-8').read()

# 5. the market gold chip duplicated the family gold count
old_chip = """    n_gold = sum(1 for e in EAS if 'gold' in e['markets'])
    chips.append(f'<button type="button" class="chip" data-kind="market" data-value="gold" aria-pressed="false">'
                 f'{esc({"en": "Gold", "ar": "الذهب"}[lang])}<span class="n">{n_gold}</span></button>')
"""
assert b.count(old_chip) == 1
b = b.replace(old_chip, '')

# 7. ids on the home sections so catalogue deep links land somewhere
pairs = [
    ("+ '<section class=\"section\">' + tpl.head_block(t(SITE['work']['eyebrow'], lang)",
     "+ '<section class=\"section\" id=\"work\">' + tpl.head_block(t(SITE['work']['eyebrow'], lang)"),
    ("+ '<section class=\"section\">' + tpl.head_block(t(SITE['prices']['title'], lang)",
     "+ '<section class=\"section\" id=\"prices\">' + tpl.head_block(t(SITE['prices']['title'], lang)"),
    ("+ '<section class=\"section\">' + tpl.head_block(t(SITE['how']['title'], lang)",
     "+ '<section class=\"section\" id=\"how\">' + tpl.head_block(t(SITE['how']['title'], lang)"),
    ("+ '<section class=\"section\">' + tpl.head_block(t(SITE['questions']['title'], lang)",
     "+ '<section class=\"section\" id=\"questions\">' + tpl.head_block(t(SITE['questions']['title'], lang)"),
    ("+ '<section class=\"section\">' + tpl.head_block(t(c['title'], lang)",
     "+ '<section class=\"section\" id=\"contact\">' + tpl.head_block(t(c['title'], lang)"),
]
for old, new in pairs:
    if b.count(old) != 1:
        print('ID MISS:', old[:60], b.count(old))
    b = b.replace(old, new)

io.open(p, 'w', encoding='utf-8').write(b)
ast.parse(b)
print('build.py written')
