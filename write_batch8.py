import io, json

p = 'data/eas-short.json'
d = json.load(io.open(p, encoding='utf-8'))

d['hedging-forex-ea4'] = {
    'en': ("Hedging Forex EA4 opens a buy and a sell at the same time. When the pair reaches twenty points of "
           "profit it opens another buy and sell, and when a trade has to be cooled it does it by multiplying "
           "the combination, which is what keeps the two sides balanced. The take profit is set in points by "
           "hand, or handed to ATR when you switch Open_ATR on, so the target follows volatility."),
    'ar': ("يفتح Hedging Forex EA4 شراءً وبيعًا في الوقت نفسه. وحين يبلغ الزوجان عشرين نقطة ربحًا يفتح شراءً "
           "وبيعًا جديدين، وحين يلزم تبريد صفقة يفعله بمضاعفة التركيبة، وهذا ما يُبقي الجهتين متوازنتين. هدف "
           "الربح يُضبط بالنقاط يدويًا، أو يُترك لـ ATR عند تشغيل Open_ATR، فيتبع الهدف التقلب."),
}

d['market-pressure-sensor-pro'] = {
    'en': ("Market Pressure Sensor Pro waits for pressure to build before it trades at all: it reads price "
           "action and volatility to judge whether a strong move is coming, and stays out while the market is "
           "weak. It works in three ways, chosen by the settings rather than by a menu: a fixed stop with a "
           "trailing stop, a recovery zone that multiplies the lot and closes everything once the count passes "
           "four trades, or a martingale sequence that keeps the lot size flat."),
    'ar': ("لا يتداول Market Pressure Sensor Pro قبل أن يتكوّن ضغط فعلي: يقرأ حركة السعر والتقلب ليحكم إن كانت "
           "هناك حركة قوية قادمة، ويبقى خارج السوق ما دام ضعيفًا. ويعمل بثلاث طرق تُختار من الإعدادات لا من "
           "قائمة: وقف ثابت مع تريلينغ ستوب، أو منطقة استرداد تضاعف اللوت وتُغلق كل شيء حين يتجاوز عدد "
           "الصفقات أربعًا، أو تسلسل مارتينغيل بحجم لوت ثابت."),
}

io.open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
print('descriptions:', len(d))
