import io, json

p = 'data/eas-short.json'
d = json.load(io.open(p, encoding='utf-8'))

d['golden-gap-zone-recovery'] = {
    'en': ("Golden Gap Zone Recovery hunts gaps on gold at M5 and only trades one that price comes back to "
           "test. Direction is confirmed with a 100-period moving average read across M30, M15 and M1, so the "
           "gap trade follows the bigger trend. When it goes wrong, recovery is stepped rather than doubled, "
           "and the terminal needs those three timeframes loaded to read the filter. It runs on MetaTrader 5."),
    'ar': ("يبحث Golden Gap Zone Recovery عن الفجوات في الذهب على إطار M5، ولا يتداول إلا الفجوة التي يعود "
           "السعر ليختبرها. يُؤكَّد الاتجاه بمتوسط 100 فترة يُقرأ على M30 وM15 وM1، فتتبع صفقة الفجوة الترند "
           "الأكبر. وإذا ساءت الصفقة فإن الاسترداد يجري على خطوات لا بمضاعفة، ويحتاج سجل الأسعار على تلك "
           "الأطر الثلاثة ليقرأ الفلتر. ويعمل على MetaTrader 5."),
}

io.open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
print('descriptions:', len(d))
