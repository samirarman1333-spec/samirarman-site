import io, json

p = 'data/eas-short.json'
d = json.load(io.open(p, encoding='utf-8'))

d['arman-flying-different'] = {
    'en': ("Arman Flying Different hangs pending orders that follow the price instead of sitting at a fixed "
           "level, so the entry waits for the market to come to it. Once a trade opens it closes on a stop "
           "loss or on a trailing stop that locks the profit in as the price keeps going. You choose whether "
           "the orders move with the price or stay static, and the lot size can be fixed or worked out from "
           "the risk you set. It is built for low-spread pairs such as USDJPY and EURUSD, and runs from M15 "
           "to H4."),
    'ar': ("يعلّق Arman Flying Different أوامر تتحرك مع السعر بدل أن تبقى على مستوى ثابت، فينتظر الدخولُ "
           "السوقَ بدل أن يطارده. وحين تُفتح الصفقة تُغلق على وقف خسارة أو على تريلينغ ستوب يحفظ الربح كلما "
           "استمر السعر في اتجاهه. تختار إن كانت الأوامر تتحرك مع السعر أو تبقى ثابتة، وحجم اللوت ثابت أو "
           "محسوب من نسبة المخاطرة التي تحددها. صُمّم للأزواج ذات السبريد المنخفض مثل USDJPY وEURUSD، ويعمل "
           "من إطار M15 إلى H4."),
}

d['arman-flying-ea-x3'] = {
    'en': ("Arman Flying EA X3 works with pending orders that hang in the market and move with the price until "
           "they are triggered, so the entry stays close to where the market actually is. After that the trade "
           "is managed by a stop loss and a trailing stop that follows the profit. Trading hours, a maximum "
           "spread and the step between consecutive orders are all configurable, and it works on any pair "
           "with a low spread, from M15 upward."),
    'ar': ("يعمل Arman Flying EA X3 بأوامر معلّقة تتحرك مع السعر حتى تُفعّل، فيبقى الدخول قريبًا من مكان "
           "السوق الفعلي. بعد ذلك تُدار الصفقة بوقف خسارة وتريلينغ ستوب يتبع الربح. ساعات التداول والحد "
           "الأقصى للسبريد والمسافة بين الأوامر المتتالية كلها قابلة للضبط، ويعمل على أي زوج بسبريد منخفض من "
           "إطار M15 فما فوق."),
}

d['arman-flying-martingale'] = {
    'en': ("Arman Flying Martingale adds to a position only when the trend filters agree, so the recovery steps "
           "are taken in a direction the market is actually moving rather than at a fixed distance from a "
           "losing trade. Entries are pending orders that follow the price, and the step between recovery "
           "entries and the lot progression are yours to set. It is built to protect capital first, which "
           "matters most on a volatile instrument like gold, and it runs on M5 for gold and from M15 to H1 "
           "on forex pairs."),
    'ar': ("لا يضيف Arman Flying Martingale إلى الصفقة إلا حين تتفق فلاتر الاتجاه، فتُتخذ خطوات الاسترداد في "
           "اتجاه يتحرك فيه السوق فعلًا لا على مسافة ثابتة من صفقة خاسرة. الدخول بأوامر معلّقة تتبع السعر، "
           "والخطوة بين أوامر الاسترداد وتدرّج حجم اللوت بين يديك. بُني ليحمي رأس المال أولًا، وهذا ما يهم "
           "أكثر على أداة متقلبة مثل الذهب، ويعمل على M5 للذهب ومن M15 إلى H1 لأزواج الفوركس."),
}

io.open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
print('descriptions stored:', len(d))
print(sorted(d))
