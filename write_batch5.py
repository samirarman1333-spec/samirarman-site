import io, json

p = 'data/eas-short.json'
d = json.load(io.open(p, encoding='utf-8'))

d['gold-synergy-pro'] = {
    'en': ("Gold Synergy Pro does not trade gold on gold alone. It builds a dollar index from seven major "
           "pairs, and only opens a gold trade when the dollar is pushing in the same direction as the "
           "gold chart, with RSI, adaptive moving averages and a price break agreeing. Every trade carries a "
           "stop loss, profit is protected with a trailing stop and break-even, and the three correlation "
           "pairs are read continuously."),
    'ar': ("لا يتداول Gold Synergy Pro الذهبَ بالذهب وحده. يبني مؤشرًا للدولار من سبعة أزواج رئيسية، ولا يفتح "
           "صفقة على الذهب إلا حين يدفع الدولار في الاتجاه نفسه الذي يشير إليه شارت الذهب، مع اتفاق RSI "
           "والمتوسطات التكيفية وكسر السعر. كل صفقة تحمل وقف خسارة، والربح محمي بتريلينغ ستوب ونقطة تعادل، "
           "وأزواج الارتباط الثلاثة تُقرأ باستمرار."),
}

d['golden-gap-hunter'] = {
    'en': ("Golden Gap Hunter works the gaps on gold at M5, but only in the direction the larger trend is "
           "already going, checked on M1, M15 and M30. When a position goes against it, the EA adds at fixed "
           "steps and then closes the recovery in groups, a few trades at a time, rather than waiting for the "
           "whole basket to turn green at once. It runs on MetaTrader 5."),
    'ar': ("يعمل Golden Gap Hunter على الفجوات في الذهب على إطار M5، لكن في اتجاه الترند الأكبر فقط، بعد "
           "التحقق عليه على M1 وM15 وM30. وإذا تحرك السوق ضد الصفقة يضيف على خطوات ثابتة، ثم يُغلق الاسترداد "
           "على مجموعات، بضع صفقات في كل مرة، بدل أن ينتظر أن تتحول السلة كلها إلى الربح دفعة واحدة. ويعمل "
           "على MetaTrader 5."),
}

io.open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
print('descriptions:', len(d))
