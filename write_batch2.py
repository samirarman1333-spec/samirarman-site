import io, json, ast

p = 'data/eas-short.json'
d = json.load(io.open(p, encoding='utf-8'))

d['btc-usd-smart-ea-x1'] = {
    'en': ("BTCUSD Smart EA X1 does not buy a breakout. It maps the previous range, watches price leave "
           "that range, and waits for it to come back inside before taking the reversal, so it trades the "
           "breakout that failed rather than the one that worked. One position at a time, a stop loss you "
           "set, a trailing stop, a spread guard and GMT trading hours keep it under control."),
    'ar': ("لا يشتري BTCUSD Smart EA X1 الاختراق. يرصد النطاق السابق، ويراقب السعر وهو يخرج منه، ثم ينتظر "
           "عودته إلى داخله قبل أن يأخذ الانعكاس، فيتداول الاختراق الذي فشل لا الذي نجح. صفقة واحدة في كل "
           "مرة، ووقف خسارة تحدده، وتريلينغ ستوب، وحماية من السبريد، وساعات تداول بتوقيت GMT."),
}

d['currency-strength-master-ea'] = {
    'en': ("Currency Strength Master EA runs from one chart and measures the eight major currencies against "
           "each other across 28 pairs, then trades the pair where the strongest meets the weakest once the "
           "moving average agrees with the direction. Each trade aims at a fixed seven points, and when the "
           "market moves against it the EA recovers with the same lot size rather than doubling, closing the "
           "series when it is in overall profit."),
    'ar': ("يعمل Currency Strength Master EA من شارت واحد، ويقيس قوة العملات الثماني الرئيسية بعضها مقابل "
           "بعض على 28 زوجًا، ثم يتداول الزوج الذي يلتقي فيه الأقوى مع الأضعف بعد أن يتفق المتوسط المتحرك مع "
           "الاتجاه. كل صفقة تستهدف سبع نقاط ثابتة، وحين يتحرك السوق ضدها يسترد بنفس حجم اللوت لا "
           "بمضاعفته، ويُغلق السلسلة حين تصبح رابحة إجمالًا."),
}

d['forex-dream-x'] = {
    'en': ("Forex Dream X follows the trend with moving averages, filters out the flat and low-volatility "
           "stretches, and then places a stop order in the direction the market is already moving rather than "
           "chasing the price. The stop loss and a trailing stop are managed for you, trading hours are yours "
           "to set, and it uses no grid, no martingale and no hedging. It is built for gold and the dollar "
           "pairs, and runs on M30."),
    'ar': ("يتبع Forex Dream X الاتجاه بالمتوسطات المتحركة، ويستبعد الفترات الهادئة قليلة التقلب، ثم يضع أمرًا "
           "معلّقًا في الاتجاه الذي يتحرك فيه السوق فعلًا بدل أن يطارد السعر. وقف الخسارة والتريلينغ ستوب "
           "يُدارَان عنك، وساعات التداول تحددها أنت، ولا شبكة ولا مارتينغيل ولا هيدج. صُمّم للذهب وأزواج "
           "الدولار، ويعمل على إطار M30."),
}

io.open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')

# pages migrate as their description lands
p = 'build.py'
s = io.open(p, encoding='utf-8').read()
old = "(build_ea_v4 if ea['slug'] in PILOT_EA else build_ea_v2)"
new = "(build_ea_v4 if ea['slug'] in EAS_SHORT else build_ea_v2)"
assert s.count(old) == 1
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8').write(s)
ast.parse(s)
print('descriptions:', len(d), '|', sorted(d))
