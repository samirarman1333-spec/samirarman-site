import io, json

p = 'data/eas-short.json'
d = json.load(io.open(p, encoding='utf-8'))

d['smart-counter-grid-pro'] = {
    'en': ("Smart Counter Grid Pro trades against the move, on purpose, and it does it with a grid that is kept "
           "in order: same lot size on every add, a breakeven on each trade as it comes into profit, and one "
           "target for the whole set, a hundred points across all positions. It also has logic for reducing a "
           "floating loss rather than letting it grow, which is the whole argument for a counter-trend system."),
    'ar': ("يتداول Smart Counter Grid Pro ضد الحركة عن قصد، ويفعلها بشبكة منظمة: حجم اللوت نفسه في كل إضافة، "
           "ونقطة تعادل لكل صفقة حين تصبح رابحة، وهدف واحد للمجموعة كلها، مئة نقطة على جميع الصفقات. ومعه "
           "منطق لتقليص الخسارة العائمة بدل أن يتركها تكبر، وهذا هو جوهر نظام يعمل ضد الاتجاه."),
}

d['smart-hedging-armor-mt5'] = {
    'en': ("The MetaTrader 5 build of Smart Hedging Armor: both sides held on one symbol and closed as a "
           "basket. When the combined profit of the open trades reaches your target, it closes the best winners "
           "with the worst losers, which is how a floating loss is pulled back instead of waited out. Auto lot "
           "from equity or a fixed lot, daily and weekly targets, and a dashboard on the chart."),
    'ar': ("نسخة MetaTrader 5 من Smart Hedging Armor: الجهتان على الرمز نفسه، وتُغلقان كسلة واحدة. حين يبلغ "
           "مجموع ربح الصفقات المفتوحة هدفك، يُغلق أفضل الرابحة مع أسوأ الخاسرة، وبهذا تُسحب الخسارة العائمة "
           "بدل انتظارها. لوت تلقائي من حقوق الملكية أو لوت ثابت، وأهداف يومية وأسبوعية، ولوحة على الشارت."),
}

d['smart-pending-breakout-ea'] = {
    'en': ("Smart Pending Breakout EA sets a Buy Stop and a Sell Stop on either side of the price, so it is "
           "ready for a break in either direction. When one fills, the other is deleted, and a trailing stop "
           "follows the winner. If the market reverses and fills both, the two are closed together with the "
           "basket rather than left fighting each other."),
    'ar': ("يضع Smart Pending Breakout EA أمر Buy Stop وأمر Sell Stop على طرفي السعر، فيكون جاهزًا للكسر في أي "
           "اتجاه. حين يُنفَّذ أحدهما يُلغى الآخر، ويتتبع تريلينغ ستوب الصفقة الرابحة. وإن انعكس السوق "
           "ونُفِّذ الأمران، يُغلقان مع السلة بدل أن يبقيا يتصارعان."),
}

io.open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
print('descriptions:', len(d))
