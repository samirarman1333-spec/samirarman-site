import io, json

p = 'data/eas-short.json'
d = json.load(io.open(p, encoding='utf-8'))

d['gold-hedging-ea'] = {
    'en': ("Gold Hedging EA trades gold on MetaTrader 4 and can hold it in both directions at once. When the "
           "market goes against it, recovery is added in stages, and at five defined levels the EA takes the "
           "profit from the winning side and uses it to close part of the losing side, so the basket is worked "
           "down step by step instead of being carried at full exposure. New cycles open only inside the "
           "trading window, with a spread limit and slippage protection."),
    'ar': ("يتداول Gold Hedging EA الذهب على MetaTrader 4، ويمكنه حمل الاتجاهين معًا. وحين يتحرك السوق ضده "
           "تُضاف مستويات الاسترداد على مراحل، وعند خمسة مستويات محددة يأخذ الربح من الجهة الرابحة ويستخدمه "
           "لإغلاق جزء من الجهة الخاسرة، فتُخفَّض السلة خطوة خطوة بدل أن تُحمل بكامل تعرضها. ولا تبدأ دورة "
           "جديدة إلا داخل نافذة التداول، مع حد للسبريد وحماية من الانزلاق."),
}

d['mosalah-ea'] = {
    'en': ("MoSalah EA builds its levels from the previous daily candles: Fibonacci lines and a daily mean, "
           "recalculated every day. It buys when price breaks up through a level with RSI below seventy and "
           "price above the mean, sells the mirror of that, and then manages the trade with break-even and a "
           "trailing stop. If price goes the other way it recovers on a grid, adding hedging layers depending "
           "on how many orders are already open, and a dollar loss limit cuts the basket."),
    'ar': ("يبني MoSalah EA مستوياته من شموع الأيام السابقة: خطوط فيبوناتشي ومتوسط يومي يُعاد حسابهما كل يوم. "
           "يشتري حين يكسر السعر مستوى صاعدًا وRSI تحت السبعين والسعر فوق المتوسط، ويبيع في الحالة المعاكسة، "
           "ثم يدير الصفقة بنقطة تعادل وتريلينغ ستوب. وإن ذهب السعر في الاتجاه الآخر يسترد على شبكة، ويضيف "
           "طبقات هيدج بحسب عدد الصفوف المفتوحة، وحد خسارة بالدولار يقطع السلة."),
}

io.open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
print('rewritten from the live pages: gold-hedging-ea, mosalah-ea')
