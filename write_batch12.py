import io, json

p = 'data/eas-short.json'
d = json.load(io.open(p, encoding='utf-8'))

d['xau-smart-grid-pro'] = {
    'en': ("XAU Smart Grid Pro is a gold grid that only runs when there is a trend to run with. It reads the "
           "trend across timeframes and checks momentum with ADX, and when the market goes sideways it stays "
           "out, which is the case a grid handles worst. Entries come off closed candles, so the signal does "
           "not repaint, and the trend is confirmed on H1 before anything is executed on M5."),
    'ar': ("XAU Smart Grid Pro شبكة على الذهب لا تعمل إلا حين يوجد اتجاه تسير معه. يقرأ الاتجاه على أكثر من "
           "إطار ويتحقق من الزخم بـ ADX، ويبقى خارج السوق حين يتذبذب، وهي الحالة التي تُسيء إلى الشبكات أكثر "
           "من غيرها. الدخول من شموع مغلقة فلا تتغير الإشارة بعدها، ويُؤكَّد الاتجاه على H1 قبل التنفيذ على "
           "M5."),
}

d['xau-smart-trend-ea-x1'] = {
    'en': ("XAU Smart Trend EA X1 finds the swings in gold with ZigZag, then reads price action at those swing "
           "highs and lows to decide whether it is looking at a reversal or a continuation, and enters in that "
           "direction. If price moves against the position it adds at set intervals to improve the average "
           "entry of the basket, and it manages the basket from there. It runs on MetaTrader 4."),
    'ar': ("يجد XAU Smart Trend EA X1 الحركات الكبيرة في الذهب بمؤشر ZigZag، ثم يقرأ حركة السعر عند تلك القمم "
           "والقيعان ليحكم إن كان أمام انعكاس أو استمرار، ويدخل في ذلك الاتجاه. وإن تحرك السعر ضد الصفقة يضيف "
           "على مسافات محددة ليحسّن متوسط دخول السلة، ويدير السلة من هناك. ويعمل على MetaTrader 4."),
}

d['arman-gold-sniper-mt5'] = {
    'en': ("The MetaTrader 5 build of Arman Gold Sniper, with the same strategy: SuperTrend and ATR for "
           "direction, an ADX filter to reject weak signals, and Bollinger Bands for the entry condition, with "
           "every trade carrying an ATR-sized stop and target. What changes on MT5 is how positions are held, "
           "so check the position accounting on your account before you attach it. It runs on M5."),
    'ar': ("نسخة MetaTrader 5 من Arman Gold Sniper بالاستراتيجية نفسها: SuperTrend وATR للاتجاه، وفلتر ADX "
           "لرفض الإشارات الضعيفة، وBollinger Bands لشرط الدخول، وكل صفقة تحمل وقفًا وهدفًا بحجم ATR. الذي "
           "يتغير في MT5 هو طريقة حمل الصفقات، فتحقق من نوع حساب الصفقات قبل أن تشغّله. ويعمل على إطار M5."),
}

io.open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
print('descriptions:', len(d))

import json as j
missing = [e['slug'] for e in (lambda: (lambda x: list(x.values()) if isinstance(x, dict) else x)(j.load(io.open('data/eas.json', encoding='utf-8'))))() if e['slug'] not in d]
print('still missing:', missing)
