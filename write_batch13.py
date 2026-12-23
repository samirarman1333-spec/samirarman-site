import io, json

p = 'data/eas-short.json'
d = json.load(io.open(p, encoding='utf-8'))

d['the-king-hedging-forex-2r-mt5'] = {
    'en': ("The King Hedging Forex 2R on MetaTrader 5: a buy and a sell opened together, each side with its own "
           "twenty-point target and its own pause, which is what the 2R in the name means. When a side needs "
           "cooling the EA adds with a different lot size. Holding both directions on one symbol needs a "
           "hedging account, because a netting account cannot carry a buy and a sell on the same symbol."),
    'ar': ("The King Hedging Forex 2R على MetaTrader 5: شراء وبيع يُفتحان معًا، ولكل جهة هدفها عند عشرين نقطة "
           "وتوقفها الخاص، وهذا معنى 2R في الاسم. وحين تحتاج جهة تبريدًا يضيف المستشار بحجم لوت مختلف. وحمل "
           "الاتجاهين على رمز واحد يحتاج حساب هيدج، لأن حساب التسوية لا يحمل شراءً وبيعًا على الرمز نفسه."),
}

io.open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
print('descriptions:', len(d))
