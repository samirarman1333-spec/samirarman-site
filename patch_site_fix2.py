import io, json, subprocess

old = json.loads(subprocess.run(['git', 'show', 'HEAD:data/site.json'], capture_output=True, text=True).stdout)
p = 'data/site.json'
d = json.load(io.open(p, encoding='utf-8'))

# the count in running text, in the hero lede too
d['hero']['lede']['en'] = d['hero']['lede']['en'].replace('Thirty-five expert advisors published',
                                                          '35+ expert advisors published')
d['hero']['lede']['ar'] = d['hero']['lede']['ar'].replace('خمسة وثلاثون مستشارًا خبيرًا منشورًا',
                                                          'أكثر من 35 مستشارًا خبيرًا منشورًا')

# the Arabic source sentence, said plainly without stray dots
d['hero']['lede']['ar'] = d['hero']['lede']['ar'].replace(
    ' أعمل على ملفك المصدري، mq4. أو mq5.، لا على ملف مُجمَّع EX4 أو EX5. والملف النهائي يعود إليك، ولا أنشره ولا أشاركه.',
    ' أعمل على ملفك المصدري بصيغة mq4 أو mq5، لا على ملف مُجمَّع بصيغة EX4 أو EX5. والملف النهائي يعود إليك، ولا أنشره ولا أشاركه.')

# the listing item keeps its detail, and adds the one thing that matters
orig = old['work']['items'][3]['body']
d['work']['items'][3]['body'] = {
    'en': orig['en'].rstrip() + ' No source file is needed for this one: send the product and I write the listing around it.',
    'ar': orig['ar'].rstrip() + ' هذه الخدمة لا تحتاج ملفًا مصدريًا: أرسل المنتج وأكتب الإعلان حوله.',
}

io.open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
json.load(io.open(p, encoding='utf-8'))
print('en lede:', d['hero']['lede']['en'])
print()
print('ar lede:', d['hero']['lede']['ar'])
print()
print('listing en:', d['work']['items'][3]['body']['en'])
