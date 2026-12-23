import io, json

p = 'data/eas-short.json'
d = json.load(io.open(p, encoding='utf-8'))

d['forex-safety'] = {
    'en': ("Forex Safety trades gold on M5, and the major pairs with it. The first trade carries a trailing "
           "stop that chases the early profit, recovery trades are added at fixed steps that adjust "
           "themselves to gold's pricing, and when the grid reaches its limit the EA opens one opposing trade "
           "to lock the exposure and pauses before it starts again, instead of letting a one-way move drain "
           "the account. A profit target in account currency closes the basket."),
    'ar': ("يتداول Forex Safety الذهب على إطار M5، ومعه الأزواج الرئيسية. تحمل الصفقة الأولى تريلينغ ستوب يتبع "
           "الربح، وتُضاف صفقات الاسترداد على مسافات ثابتة تتكيف مع تسعير الذهب، وحين تبلغ الشبكة حدها يفتح "
           "صفقة معاكسة واحدة يُقفل بها التعرض ثم يتوقف مؤقتًا قبل أن يبدأ من جديد، بدل أن يترك حركة في "
           "اتجاه واحد تستنزف الحساب. وهدف ربح بعملة الحساب يُغلق السلة."),
}

d['forex-safety-ea2'] = {
    'en': ("Forex Safety EA2 trades only when ADX says the market is really trending, and then it puts a Buy "
           "Stop and a Sell Stop on either side of the price, so whichever way it breaks out is the way it "
           "goes. A trailing stop follows the winner, profitable orders are closed in groups to clear "
           "exposure while the cycle keeps running, and a dollar profit target or a dollar loss limit closes "
           "everything."),
    'ar': ("لا يتداول Forex Safety EA2 إلا حين يقول ADX إن السوق في اتجاه حقيقي، ثم يضع أمر Buy Stop وأمر Sell "
           "Stop على طرفي السعر، فيأخذ الاتجاه الذي يخرج منه أولًا. يتتبع تريلينغ ستوب الصفقة الرابحة، وتُغلق "
           "الصفقات الرابحة على مجموعات لتفريغ التعرض مع استمرار الدورة، وهدف ربح بالدولار أو حد خسارة "
           "بالدولار يُغلق كل شيء."),
}

d['gold-gap-trading-ea'] = {
    'en': ("Gold Gap Trading EA waits for a gap on gold to be retested instead of trading it the moment it "
           "opens. The trend is read on M15 with a 21-period moving average while the trade is executed on "
           "M5, so the entry goes with the larger move, and it fires only when price action breaks the recent "
           "high or low in that direction. It runs on MetaTrader 5."),
    'ar': ("ينتظر Gold Gap Trading EA أن يُعاد اختبار الفجوة على الذهب بدل أن يتداولها لحظة انفتاحها. يُقرأ "
           "الاتجاه على M15 بمتوسط 21، وتُنفَّذ الصفقة على M5، فيأتي الدخول مع الحركة الأكبر، ولا يتحرك إلا "
           "حين يكسر السعر أحدث قمة أو قاع في ذلك الاتجاه. ويعمل على MetaTrader 5."),
}

io.open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
print('descriptions:', len(d))
