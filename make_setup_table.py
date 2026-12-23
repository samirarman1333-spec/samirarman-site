import re, io, glob, json

eas = json.load(io.open('data/eas.json', encoding='utf-8'))
if isinstance(eas, dict):
    eas = list(eas.values())
meta = {e['slug']: e for e in eas}
MARK = {'gold': 'Gold', 'forex': 'Forex', 'btc': 'Bitcoin'}

rows = []
for f in sorted(glob.glob('docs/ea/*/index.html')):
    slug = f.split('/')[2]
    h = io.open(f, encoding='utf-8').read()
    block = ''
    m = re.search(r'<h[23][^>]*>[^<]*[Rr]ecommended[^<]*</h[23]>(.*?)(<h[23]|</section>)', h, re.S)
    if m:
        block = re.sub(r'<[^>]+>', ' ', m.group(1))
        block = re.sub(r'\s+', ' ', block).strip()

    def grab(label):
        mm = re.search(label + r'\s*:?\s*(.*?)(?=(?:Platform|Timeframes?|Symbols?|Pairs|Suggested|Minimum|Starting|Lot|Account|Broker|VPS|Trading style|Execution)\b|$)', block, re.I)
        return (mm.group(1) or '').strip(' .;')[:90] if mm else ''

    rows.append({
        'page': slug,
        'spec': meta[slug]['platform'],
        'setup': grab('Platform'),
        'timeframes': grab('Timeframes?'),
        'symbols': grab('Symbols?'),
        'pairs': grab('Suggested currency pairs|Pairs'),
        'market': MARK.get(meta[slug]['markets'][0], meta[slug]['markets'][0]),
        'has_block': bool(block),
    })

with io.open('/downloads/ea-setup-table.md', 'w', encoding='utf-8') as out:
    out.write('# Recommended setup block, one row per English EA page\n\n')
    out.write('| page | spec platform | setup block platform | timeframes | symbols | pairs | market |\n')
    out.write('| --- | --- | --- | --- | --- | --- | --- |\n')
    for r in rows:
        out.write('| %s | %s | %s | %s | %s | %s | %s |\n' % (
            r['page'], r['spec'], r['setup'], r['timeframes'], r['symbols'], r['pairs'], r['market']))

print('rows', len(rows), 'with setup block', sum(1 for r in rows if r['has_block']))
print('no setup block:', [r['page'] for r in rows if not r['has_block']])
for r in rows:
    sp = r['setup']
    if sp and ('MT4' in sp or 'MT5' in sp or 'MetaTrader' in sp):
        norm = sp.replace('MetaTrader 4', 'MT4').replace('MetaTrader 5', 'MT5').replace(' (MT4)', '').replace(' (MT5)', '')
        if r['spec'] not in norm:
            print('PLATFORM MISMATCH', r['page'], '| spec', r['spec'], '| block', sp)
