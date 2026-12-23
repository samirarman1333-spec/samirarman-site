import io, json

p = 'data/site.json'
d = json.load(io.open(p, encoding='utf-8'))

# 1. privacy
d['hero']['facts'][2] = {"en": "Full source in, full source out",
                         "ar": "الكود كاملًا دخولًا وخروجًا"}

# the plain sentence, where the promise first appears: the hero lede
en_lede = d['hero']['lede']['en']
ar_lede = d['hero']['lede']['ar']
add_en = (" I work from your source file, the .mq4 or .mq5, rather than a compiled EX4 or EX5. "
          "The finished file goes back to you, and I do not publish or share it.")
add_ar = (" أعمل على ملفك المصدري، mq4. أو mq5.، لا على ملف مُجمَّع EX4 أو EX5. "
          "والملف النهائي يعود إليك، ولا أنشره ولا أشاركه.")
if 'rather than a compiled' not in en_lede:
    d['hero']['lede']['en'] = en_lede.rstrip() + add_en
if 'EX5' not in ar_lede:
    d['hero']['lede']['ar'] = ar_lede.rstrip() + add_ar

# 2. the heading over four items
d['work']['title'] = {"en": "Four ways I can help with your trading tools.",
                      "ar": "أربع طرق أساعدك بها في أدوات تداولك."}

# the listing item must not imply source is needed
for it in d['work']['items']:
    if it['title']['en'].lower().startswith('the listing'):
        it['body'] = {
            'en': ("A description in English and images for your product page. "
                   "No source file is needed for this one: send the product and I write the listing around it."),
            'ar': ("وصف بالإنجليزية وصور لصفحة منتجك. هذه الخدمة لا تحتاج ملفًا مصدريًا: أرسل المنتج وأكتب الإعلان حوله."),
        }

# 3. price rows
d['prices']['rows'][0]['covers'] = {
    "en": "In MQL4 or MQL5, from your specification, delivered as full source that stays yours",
    "ar": "بـ MQL4 أو MQL5، من مواصفاتك، ويُسلَّم كودًا كاملًا يبقى لك"}
d['prices']['rows'][1]['covers'] = {
    "en": "On an existing source file of yours",
    "ar": "على ملف مصدري تملكه"}
d['prices']['rows'][2]['covers'] = {
    "en": "Either direction, full source in and full source out",
    "ar": "في أي اتجاه، الكود كاملًا دخولًا وخروجًا"}

# 6. the count in running text
d['catalogue']['title'] = {"en": "35+ expert advisors, one catalogue.",
                           "ar": "أكثر من 35 مستشارًا خبيرًا في كتالوج واحد."}

io.open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
json.load(io.open(p, encoding='utf-8'))
print('site.json updated structurally')
print('hero lede en tail:', d['hero']['lede']['en'][-160:])
print('listing item body:', d['work']['items'][3]['body']['en'][:120])
