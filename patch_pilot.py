import io, json, ast

# --- pilot data -------------------------------------------------------------
short = json.load(io.open('data/eas-short.json', encoding='utf-8'))
short['smart-hedging-armor'] = {
    'en': ("Smart Hedging Armor holds both sides of the market on one symbol and closes them as a basket. "
           "When the combined profit of all open trades reaches your target, it closes the best winners "
           "together with the worst losers, which is how it pulls a floating loss back instead of waiting "
           "for one trade to recover. Lot size can follow your equity or stay fixed, daily and weekly "
           "profit targets are built in, and a dashboard on the chart shows balance, equity, floating "
           "profit, drawdown and spread. It runs on M5, on a hedging account."),
    'ar': ("يحمل Smart Hedging Armor الجهتين على الرمز نفسه، ويُغلق الصفقات كسلة واحدة. حين يبلغ مجموع ربح "
           "الصفقات المفتوحة هدفك، يُغلق أفضل الصفقات الرابحة مع أسوأ الخاسرة معًا، وبهذا يسحب الخسارة "
           "العائمة بدل أن ينتظر صفقة واحدة لتعود. يمكن أن يتبع حجم اللوت رصيدك أو يبقى ثابتًا، وأهداف "
           "الربح اليومية والأسبوعية مدمجة، ولوحة على الشارت تُظهر الرصيد وحقوق الملكية والربح العائم "
           "والتراجع والسبريد. يعمل على إطار M5 على حساب هيدج."),
}
io.open('data/eas-short.json', 'w', encoding='utf-8').write(json.dumps(short, ensure_ascii=False, indent=2) + '\n')

p = 'build.py'
s = io.open(p, encoding='utf-8').read()

s = s.replace("PILOT_EA = {'arman-gold-sniper'}", "PILOT_EA = {'smart-hedging-armor'}")

old = '''def ea_cover(slug):
    """The cover image for a product, or None. The approved artwork lands in
    assets/img/cover/; until it does, the catalogue plate stands in, and if
    neither exists the page simply has no image rather than a dead frame."""
    rel_path = 'assets/img/cover/%s.webp' % slug
    if os.path.exists(os.path.join(ROOT, 'docs', rel_path)):
        return rel_path
    return None'''
new = '''def ea_cover(ea):
    """The approved cover image for a product, or None. Only artwork that has been
    approved counts: a product without one ships with no image at all, never with
    the catalogue plate or a placeholder."""
    slug = ea['slug']
    plat = ea['platform'].lower()
    candidates = ['assets/img/cover/%s.webp' % slug,
                  'assets/img/cover-%s.webp' % slug,
                  'assets/img/cover-%s-%s.webp' % (slug, plat)]
    for rel_path in candidates:
        if os.path.exists(os.path.join(ROOT, 'docs', rel_path)):
            return rel_path
    return None'''
assert s.count(old) == 1
s = s.replace(old, new)
s = s.replace("    cover = ea_cover(slug)", "    cover = ea_cover(ea)")
io.open(p, 'w', encoding='utf-8').write(s)
ast.parse(s)
print('patched; cover call sites:', s.count('ea_cover(ea)'))
