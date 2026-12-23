"""Fill the eight legal documents with the values the parent supplied and store
them as site source under data/legal/<lang>/<slug>.md.

Placeholders deliberately left open in the refund policy stay open in a way the
page can carry: the money returns by the same method and the timing follows the
provider, the closing period is agreed in writing per job, and the two brackets
about money already paid are removed rather than invented.
"""
import io, os, re

SRC = '/downloads'
DST = 'data/legal'

FILES = [
    ('en', 'privacy', 'privacy.en-9d6c0f14.md'),
    ('en', 'terms', 'terms.en-5567d227.md'),
    ('en', 'refund', 'refund.en-613113b8.md'),
    ('en', 'risk', 'risk.en-e0213e41.md'),
    ('ar', 'privacy', 'privacy.ar-e28f80c1.md'),
    ('ar', 'terms', 'terms.ar-bc41e013.md'),
    ('ar', 'refund', 'refund.ar-ede1d964.md'),
    ('ar', 'risk', 'risk.ar-e0ae0dfa.md'),
]

# (placeholder, replacement, expected count) — a line ending in REPL_DROP is deleted whole.
DROP = object()

COMMON = {
    'en': [
        ('[contact email address]', 'samirarman1333@gmail.com', None),
    ],
    'ar': [
        ('[البريد الإلكتروني للتواصل]', 'samirarman1333@gmail.com', None),
    ],
}

PER_FILE = {
    ('en', 'privacy'): [
        ('[BUSINESS OR TRADING NAME, if you trade under one]. ', '', 1),
        ('- The Telegram or email conversation: [how long you keep a finished conversation, for example one year].',
         '- The Telegram or email conversation: one year.', 1),
        ('- Payment records: [how long the law where you are requires you to keep them].',
         '- Payment records: I keep no separate ledger. What the payment provider shows is the record, and that is where it stays.', 1),
        ('[If the Exness partner dashboard shows you anything more than that, say what here.]',
         'That is the whole of it: the record of an account opened through the link, the commission on it, and no account details.', 1),
    ],
    ('ar', 'privacy'): [
        ('[الاسم التجاري إن كنت تعمل باسم تجاري]. ', '', 1),
        ('- محادثة تيليجرام أو البريد: [المدة التي تحتفظ بها بمحادثة منتهية، مثل سنة واحدة].',
         '- محادثة تيليجرام أو البريد: سنة واحدة.', 1),
        ('- سجلات الدفع: [المدة التي يُلزمك القانون في بلدك بالاحتفاظ بها].',
         '- سجلات الدفع: لا أحتفظ بدفتر حسابات منفصل. ما تعرضه خدمة الدفع هو السجل، وهو حيث يبقى.', 1),
        ('[إن كانت لوحة برنامج الشركاء في Exness تعرض لك أكثر من ذلك، اكتبه هنا.]',
         'وهذا كل ما يظهر لي: سجل حساب فُتح عبر الرابط، والعمولة عليه، ولا تفاصيل عن الحساب.', 1),
    ],
    ('en', 'terms'): [
        ('[BUSINESS OR TRADING NAME, if you trade under one]. ', '', 1),
        ('[country]', 'Egypt', 2),
        ('[Do the prices include any tax you are required to charge? Say yes or no here.]', DROP, 1),
    ],
    ('ar', 'terms'): [
        ('[الاسم التجاري إن كنت تعمل باسم تجاري]. ', '', 1),
        ('[البلد]', 'مصر', 2),
        ('[هل تشمل الأسعار أي ضريبة يُلزمك القانون بتحصيلها؟ اكتب نعم أو لا هنا.]', DROP, 1),
    ],
    ('en', 'refund'): [
        ('A return takes [number of working days, for example 3].',
         'The timing follows the payment provider.', 1),
        ("If I don't hear from you for [days of silence before the job is closed], I close the job. [Then say what happens to the money paid: returned, held, or kept.]",
         'If I don't hear from you for the period we agreed in writing for that job, I close the job.', 1),
        ('[If you stop the job because the specification changed, say here what you return: nothing, the part not started, or something else.]', DROP, 1),
    ],
    ('ar', 'refund'): [
        ('وتستغرق الإعادة [عدد أيام العمل، مثل 3].', 'والتوقيت يتبع خدمة الدفع.', 1),
        ('وإن لم أسمع منك [عدد أيام الصمت قبل إغلاق العمل]، أُغلق العمل. [اكتب هنا ما يحدث للمبلغ المدفوع: يُعاد، أو يُحتفظ به، أو غير ذلك.]',
         'وإن لم أسمع منك المدة التي نتفق عليها كتابةً لكل عمل، أُغلق العمل.', 1),
        ('[إن أوقفت العمل لأن المواصفات تغيّرت، اكتب هنا ما تُعيده: لا شيء، أو الجزء الذي لم يبدأ، أو غير ذلك.]', DROP, 1),
    ],
}


def drop_line(text, needle):
    lines = text.split('\n')
    out = []
    hit = 0
    for line in lines:
        if needle in line:
            hit += 1
            continue
        out.append(line)
    # a dropped sentence leaves the blank line that followed it; collapse a doubled blank
    joined = '\n'.join(out)
    joined = re.sub(r'\n{3,}', '\n\n', joined)
    return joined, hit


def main():
    for lang, slug, fn in FILES:
        text = io.open(os.path.join(SRC, fn), encoding='utf-8').read()
        for old, new, expect in COMMON[lang] + PER_FILE.get((lang, slug), []):
            if new is DROP:
                text, hit = drop_line(text, old)
                assert hit == expect, (fn, old[:40], hit)
            else:
                hit = text.count(old)
                assert (hit >= 1 if expect is None else hit == expect), (fn, old[:40], hit)
                text = text.replace(old, new)
        assert '[contact' not in text
        left = [l for l in text.split('\n') if '[' in l and '](' not in l]
        d = os.path.join(DST, lang)
        os.makedirs(d, exist_ok=True)
        io.open(os.path.join(d, slug + '.md'), 'w', encoding='utf-8').write(text)
        print('wrote %s/%s.md' % (lang, slug), '| bracket lines left:', len(left))
        for l in left:
            print('    !', l[:160])


main()
