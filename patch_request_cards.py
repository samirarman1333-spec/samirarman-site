import io, ast

p = 'build.py'
s = io.open(p, encoding='utf-8').read()

reps = [
    ('"title": {"en": "A conversion between MQL4 and MT5", "ar": "تحويل بين MQL4 و MT5"}',
     '"title": {"en": "A conversion between MQL4 and MQL5", "ar": "تحويل بين MQL4 و MQL5"}'),
    ('"body": {"en": "In either direction, open source in and open source out.",\n              "ar": "في أي اتجاه، مفتوح المصدر دخولًا وخروجًا."}',
     '"body": {"en": "In either direction, full source in and full source out.",\n              "ar": "في أي اتجاه، الكود كاملًا دخولًا وخروجًا."}'),
    ('"body": {"en": "On an open-source file you already own, with a price agreed before I start.",\n              "ar": "على ملف مفتوح المصدر تملكه، بسعر نتفق عليه قبل أن أبدأ."}',
     '"body": {"en": "On an existing source file of yours, with a price agreed before I start.",\n              "ar": "على ملف مصدري تملكه، بسعر نتفق عليه قبل أن أبدأ."}'),
    ('"body": {"en": "A description in English and the five images the product page needs.",\n              "ar": "وصف بالإنجليزية وخمس صور تحتاجها صفحة المنتج."}',
     '"body": {"en": "A description in English and the five images the product page needs. No source file is needed for this one.",\n              "ar": "وصف بالإنجليزية وخمس صور تحتاجها صفحة المنتج. هذه الخدمة لا تحتاج ملفًا مصدريًا."}'),
]
for old, new in reps:
    if s.count(old) != 1:
        print('MISS', s.count(old), old[:60])
    s = s.replace(old, new)

io.open(p, 'w', encoding='utf-8').write(s)
ast.parse(s)
print('request cards patched')
