import io, json

p = 'data/eas-short.json'
d = json.load(io.open(p, encoding='utf-8'))

d['hedge-gold-smart-arman'] = {
    'en': ("Hedge Gold Smart Arman waits for volatility to contract before it does anything. It reads "
           "Bollinger Bands at twenty periods and two deviations to see the bands tightening, uses ATR at "
           "fourteen to size its distances and profit targets to the market's own movement, and lets ADX "
           "judge whether a trend is really there. Then it works both sides of the trade with automated "
           "management instead of opening into any move at all."),
    'ar': ("ينتظر Hedge Gold Smart Arman أن ينكمش التقلب قبل أن يفعل شيئًا. يقرأ Bollinger Bands على عشرين فترة "
           "وانحرافين ليرى النطاقين يضيقان، ويستخدم ATR على أربع عشرة ليضبط مسافاته وأهداف ربحه على حركة "
           "السوق نفسها، ويترك ADX يحكم إن كان هناك اتجاه فعلًا. ثم يعمل على جهتي الصفقة بإدارة آلية بدل أن "
           "يدخل في أي حركة كانت."),
}

d['hedging-forex-ea1'] = {
    'en': ("Hedging Forex EA1 opens one trade, and when the market goes against it, it adds the other side and "
           "then keeps adding at set intervals, so the position becomes a basket rather than a single bet. The "
           "basket is watched as a whole and closed when the combined profit reaches your target, and an "
           "optional ATR take profit lets that target follow volatility instead of sitting at a fixed "
           "distance."),
    'ar': ("يفتح Hedging Forex EA1 صفقة واحدة، وحين يتحرك السوق ضدها يضيف الجهة الأخرى ثم يستمر في الإضافة على "
           "مسافات محددة، فتصبح الصفقة سلة لا رهانًا واحدًا. تُراقب السلة كوحدة واحدة وتُغلق حين يبلغ الربح "
           "المجموع هدفك، وهدف ربح اختياري بـ ATR يجعل الهدف يتبع التقلب بدل أن يبقى على مسافة ثابتة."),
}

d['hedging-forex-ea1-mt5-ar'] = {
    'en': ("The MetaTrader 5 build of Hedging Forex EA1: one entry, then the other side and a grid when the "
           "market moves against it, with the whole basket closed on a profit target. One thing is required "
           "on MT5 that MT4 did not need: the account has to be a hedging account, because a netting account "
           "cannot hold a buy and a sell on the same symbol at once, and the strategy depends on holding "
           "both."),
    'ar': ("نسخة MetaTrader 5 من Hedging Forex EA1: صفقة أولى، ثم الجهة الأخرى وشبكة حين يتحرك السوق ضدها، "
           "وتُغلق السلة كلها على هدف ربح. وفي MT5 شرط لم يكن في MT4: يجب أن يكون الحساب حساب هيدج، لأن "
           "حساب التسوية لا يستطيع حمل شراء وبيع على الرمز نفسه في الوقت ذاته، والاستراتيجية قائمة على حملهما "
           "معًا."),
}

io.open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
print('descriptions:', len(d))
