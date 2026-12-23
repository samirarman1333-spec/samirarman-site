import io, json

p = 'data/eas-short.json'
d = json.load(io.open(p, encoding='utf-8'))

d['mosalah-ea'] = {
    'en': ("MoSalah EA takes its levels from the Fibonacci of the previous candle on M5 and works the currency "
           "pairs only. It is placed on three pairs, GBPUSD, GBPJPY and GBPAUD, with the same settings, but it "
           "holds one of them at a time until that one closes in profit. The target is seven points, and the "
           "stop loss and take profit inputs are deliberately left off."),
    'ar': ("يأخذ MoSalah EA مستوياته من فيبوناتشي الشمعة السابقة على إطار M5، ويعمل على أزواج العملات فقط. "
           "يوضع على ثلاثة أزواج، GBPUSD وGBPJPY وGBPAUD، بالإعدادات نفسها، لكنه يحمل زوجًا واحدًا في كل مرة "
           "حتى يُغلق رابحًا. الهدف سبع نقاط، وإدخالا وقف الخسارة وأخذ الربح متروكان عن قصد."),
}

d['ninja-forex-ea'] = {
    'en': ("Ninja Forex EA carries two systems in one, and you choose between them in the settings: a "
           "contrarian mode that trades against the move, and a trend mode that goes with it. Entries are "
           "pending orders held at the price levels the EA tracks, and the trades are managed together as a "
           "basket. Spread protection, automated risk management and a live panel on the chart come with it."),
    'ar': ("يحمل Ninja Forex EA نظامين في واحد، وتختار بينهما من الإعدادات: وضع معاكس يتداول ضد الحركة، ووضع "
           "مع الاتجاه يسير معها. الدخول بأوامر معلّقة تُحفظ عند المستويات التي يرصدها المستشار، وتُدار "
           "الصفقات معًا كسلة. ومعه حماية من السبريد وإدارة آلية للمخاطرة ولوحة حيّة على الشارت."),
}

d['recovery-zone-ea5'] = {
    'en': ("Recovery Zone EA5 enters when two closed candles in a row point the same way, then switches to a "
           "zone recovery if the trade goes against it: alternating pending orders, a lot progression you "
           "control, a trailing stop, and protection at basket level. A panel on the chart shows what the "
           "cycle is doing while it runs, and it trades forex and metals."),
    'ar': ("يدخل Recovery Zone EA5 حين تشير شمعتان مغلقتان متتاليتان في الاتجاه نفسه، ثم ينتقل إلى استرداد "
           "بالنطاق إن تحركت الصفقة ضده: أوامر معلّقة متبادلة، وتدرّج في اللوت تضبطه أنت، وتريلينغ ستوب، "
           "وحماية على مستوى السلة. ولوحة على الشارت تُظهر ما تفعله الدورة أثناء عملها، ويعمل على الفوركس "
           "والمعادن."),
}

io.open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
print('descriptions:', len(d))
