import io, json

p = 'data/eas-short.json'
d = json.load(io.open(p, encoding='utf-8'))

d['the-king-hedging-forex'] = {
    'en': ("The King Hedging Forex opens buy and sell, then adds to them on a step and a lot progression you "
           "set, and closes the whole basket together when it reaches a weighted break-even. It is built for "
           "someone who understands averaging and the margin a basket can ask for, and it runs on "
           "MetaTrader 4."),
    'ar': ("يفتح The King Hedging Forex شراءً وبيعًا، ثم يضيف إليهما على خطوة وتدرّج في اللوت تحددهما أنت، "
           "ويُغلق السلة كلها معًا حين تبلغ تعادلًا مرجّحًا. صُنع لمن يفهم التعديل بمتوسط والهامش الذي قد "
           "تطلبه السلة، ويعمل على MetaTrader 4."),
}

d['the-king-hedging-forex-2r'] = {
    'en': ("The King Hedging Forex 2R opens a buy and a sell together and gives each side the same target: "
           "twenty points. When it has to cool a position it opens further trades with a different lot size "
           "and pauses the side that is working against it, then resumes. Either direction can end the cycle "
           "in profit."),
    'ar': ("يفتح The King Hedging Forex 2R شراءً وبيعًا معًا، ويعطي كل جهة الهدف نفسه: عشرين نقطة. وحين يلزم "
           "تبريد صفقة يفتح صفقات أخرى بحجم لوت مختلف ويوقف الجهة التي تعمل ضدها، ثم يعود. وأي اتجاه يمكن أن "
           "يُنهي الدورة بالربح."),
}

d['the-top-king-hedging-forex'] = {
    'en': ("The Top King Hedging Forex does not trade on arrival. It waits for a strong move across the "
           "previous four candles, and only when the market settles into a range after that move does it act, "
           "so it trades the calm after the volatility rather than the volatility itself. It runs on the "
           "fifteen-minute chart."),
    'ar': ("لا يتداول The Top King Hedging Forex عند وصوله. ينتظر حركة قوية على الشموع الأربع السابقة، ولا "
           "يتحرك إلا حين يستقر السوق في نطاق بعد تلك الحركة، فيتداول الهدوء الذي يعقب التقلب لا التقلب نفسه. "
           "ويعمل على شارت الخمس عشرة دقيقة."),
}

io.open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
print('descriptions:', len(d))
