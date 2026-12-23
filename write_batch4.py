import io, json

p = 'data/eas-short.json'
d = json.load(io.open(p, encoding='utf-8'))

d['gold-hedging-ea'] = {
    'en': ("Gold Hedging EA holds gold in both directions at once and lets the winning side pay for the "
           "losing one. When the market moves against a position it adds recovery levels, and at set points "
           "along the way, at six, eleven, sixteen, twenty-one and twenty-five open orders, it closes the "
           "oldest losing trades against the profit it already has. Trading hours and spread protection are "
           "built for the speed of gold."),
    'ar': ("يحمل Gold Hedging EA الذهب في الاتجاهين معًا، ويترك الجهة الرابحة تدفع عن الخاسرة. حين يتحرك "
           "السوق ضد صفقة يضيف مستويات استرداد، وعند نقاط محددة في الطريق، عند ستة وأحد عشر وستة عشر وواحد "
           "وعشرين وخمسة وعشرين صفقة مفتوحة، يُغلق أقدم الصفقات الخاسرة مقابل الربح الذي بين يديه. وساعات "
           "التداول وحماية السبريد مبنيّة على سرعة الذهب."),
}

d['gold-martingale-smart-ea'] = {
    'en': ("Gold Martingale Smart EA takes the first trade only when the moving averages, RSI and a price "
           "action break all point the same way, so the grid behind it starts with the trend rather than "
           "against it. If the market turns, it averages in at a step you set, keeping the entries apart so "
           "it does not fill the whole recovery inside a narrow range, and it closes the basket as a whole at "
           "break-even or in profit. It is calibrated for gold and also trades the major pairs."),
    'ar': ("لا يأخذ Gold Martingale Smart EA الصفقة الأولى إلا حين تتفق المتوسطات المتحركة وRSI وكسر حركة "
           "السعر على اتجاه واحد، فتبدأ الشبكة خلفه مع الاتجاه لا ضده. وإن انعكس السوق فإنه يعدّل بمتوسط على "
           "خطوة تحددها، ويُبقي الدخولات متباعدة حتى لا تُستهلك الشبكة داخل نطاق ضيق، ثم يُغلق السلة كوحدة "
           "عند التعادل أو بالربح. مُعاير للذهب ويتداول الأزواج الرئيسية أيضًا."),
}

d['gold-smart-ea-x2'] = {
    'en': ("Gold Smart EA X2 trades gold only, and it does not read gold alone. It watches the dollar against "
           "AUD, CAD and CHF, works out which way the dollar is pushing, and then looks for confirmation on "
           "the gold chart before it opens anything. Stops, a trailing stop and the lot sizing are all yours "
           "to set, and it runs on M5."),
    'ar': ("يتداول Gold Smart EA X2 الذهب وحده، ولا يقرأ الذهب وحده. يراقب الدولار مقابل AUD وCAD وCHF، "
           "ويستنتج في أي اتجاه يدفع الدولار، ثم يبحث عن تأكيد على شارت الذهب قبل أن يفتح أي صفقة. الوقف "
           "والتريلينغ ستوب وحجم اللوت كلها بيدك، ويعمل على إطار M5."),
}

io.open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
print('descriptions:', len(d))
