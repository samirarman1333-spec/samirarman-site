#!/usr/bin/env python3
"""Build the daily reading for /recommendations/ and draw its two charts.

What it does, in order:

1. Fetches daily candles for the seven dollar pairs from Yahoo's chart endpoint
   (no key), retries a few times, and drops any bar that is still forming.
2. Ranks the eight majors by their average change against the other seven over
   the last five sessions, taken from the crosses the seven pairs give.
3. Takes the strongest against the weakest, builds the pair and the side, and
   reads the daily pivots off that pair's last completed bar. Entry is the
   pivot, stop the next pivot beyond it, target the first pivot that gives at
   least 1.5 times the risk.
4. Settles the previous call from 15-minute bars: filled only if price reached
   the entry, void if it never did, the stop if a single bar touched both, and
   the session close if neither level was reached. Nothing is ever deleted.
5. Writes data/reco.json and the four charts - English and Arabic, two sizes.

The numbers on the page are this file and nothing else. A failure here leaves
the last good data/reco.json in place, so the page never shows a call that is
not backed by data.

    python tools/fetch_reco.py                 # write the data and the charts
    python tools/fetch_reco.py --out /tmp/x.json --img-dir /tmp/img
"""
import argparse
import datetime
import json
import os
import sys
import time
import urllib.request
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data/reco.json')
IMG_DIR = os.path.join(ROOT, 'assets/img/reco')
FONT_REGULAR = os.path.join(ROOT, 'tools/fonts/NotoSansArabic-Regular.ttf')
FONT_BOLD = os.path.join(ROOT, 'tools/fonts/NotoSansArabic-SemiBold.ttf')

# The seven dollar pairs give all eight majors and every cross between them.
PAIRS = ['EURUSD', 'GBPUSD', 'AUDUSD', 'NZDUSD', 'USDJPY', 'USDCHF', 'USDCAD']
MAJORS = ['USD', 'EUR', 'GBP', 'JPY', 'CHF', 'CAD', 'AUD', 'NZD']
LOOKBACK = 5
MIN_RR = 1.5
UA = 'Mozilla/5.0 (compatible; samirarman-site reco/1.0)'
CAIRO = ZoneInfo('Africa/Cairo')


# ------------------------------------------------------------------ fetching
def _get(symbol, interval, rng, tries=4):
    url = ('https://query1.finance.yahoo.com/v8/finance/chart/%s'
           '?interval=%s&range=%s' % (symbol, interval, rng))
    last = None
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA,
                                                       'Accept': 'application/json'})
            with urllib.request.urlopen(req, timeout=25) as r:
                payload = json.load(r)
            result = payload['chart']['result']
            if not result:
                raise ValueError('empty result')
            res = result[0]
            stamps = res['timestamp']
            q = res['indicators']['quote'][0]
            bars = []
            for i, ts in enumerate(stamps):
                o, h, l, c = q['open'][i], q['high'][i], q['low'][i], q['close'][i]
                if None in (o, h, l, c):
                    continue
                day = datetime.datetime.utcfromtimestamp(ts).date().isoformat()
                bars.append({'date': day, 'o': o, 'h': h, 'l': l, 'c': c})
            if not bars:
                raise ValueError('no complete bars')
            return bars
        except Exception as exc:                      # noqa: BLE001 - retried
            last = exc
            if attempt < tries - 1:
                time.sleep(2 * (attempt + 1))
    raise RuntimeError('%s %s: %s' % (symbol, interval, last))


def daily(symbol):
    """Daily bars, with any bar that is still forming dropped."""
    bars = _get(symbol, '1d', '3mo')
    today = datetime.datetime.utcnow().date().isoformat()
    out = []
    for b in bars:
        if b['date'] >= today:          # the current day's bar is still moving
            continue
        if b['h'] == b['l']:            # a closed market prints a flat bar
            continue
        out.append(b)
    if not out:
        raise RuntimeError('%s: no completed daily bar' % symbol)
    return out


# ------------------------------------------------------------------ the maths
def usd_per(cur, close_by_pair, day):
    """How many dollars one unit of `cur` buys on `day`."""
    if cur == 'USD':
        return 1.0
    direct = cur + 'USD'
    if direct in close_by_pair:
        return close_by_pair[direct][day]
    return 1.0 / close_by_pair['USD' + cur][day]


def strength_table(daily_by_pair):
    days = sorted(set.intersection(*[set(b['date'] for b in bars)
                                     for bars in daily_by_pair.values()]))
    if len(days) < LOOKBACK + 1:
        raise RuntimeError('not enough sessions for a five-day reading')
    close = {p: {b['date']: b['c'] for b in bars} for p, bars in daily_by_pair.items()}
    first, last = days[-LOOKBACK - 1], days[-1]
    out = []
    for cur in MAJORS:
        changes = []
        for other in MAJORS:
            if other == cur:
                continue
            now = usd_per(cur, close, last) / usd_per(other, close, last)
            then = usd_per(cur, close, first) / usd_per(other, close, first)
            changes.append((now / then - 1.0) * 100.0)
        out.append({'code': cur, 'pct': round(sum(changes) / len(changes), 2)})
    out.sort(key=lambda r: -r['pct'])
    return out, last


def pivots(bar):
    h, l, c = bar['h'], bar['l'], bar['c']
    p = (h + l + c) / 3.0
    return {'P': p, 'R1': 2 * p - l, 'S1': 2 * p - h,
            'R2': p + (h - l), 'S2': p - (h - l),
            'R3': h + 2 * (p - l), 'S3': l - 2 * (h - p)}


def make_call(strength, daily_by_pair):
    strong, weak = strength[0]['code'], strength[-1]['code']
    if strong == 'USD':
        pair = weak + 'USD'
        side = 'SELL'
    elif weak == 'USD':
        pair = strong + 'USD'
        side = 'BUY'
    elif (strong + 'USD') in daily_by_pair and (weak + 'USD') in daily_by_pair:
        pair = strong + weak
        side = 'BUY'
    else:
        pair = strong + weak
        side = 'BUY'
    bars = daily_by_pair.get(pair)
    if bars is None:
        bars = daily(pair + '=X')
    bar = bars[-1]
    lv = {k: round(v, 5) for k, v in pivots(bar).items()}
    entry = lv['P']
    if side == 'SELL':
        stop = lv['R1']
        risk = stop - entry
        ladder = [('S1', lv['S1']), ('S2', lv['S2']), ('S3', lv['S3'])]
        target_name, target = next(((n, v) for n, v in ladder if entry - v >= MIN_RR * risk), ladder[-1])
        rr = (entry - target) / risk
    else:
        stop = lv['S1']
        risk = entry - stop
        ladder = [('R1', lv['R1']), ('R2', lv['R2']), ('R3', lv['R3'])]
        target_name, target = next(((n, v) for n, v in ladder if v - entry >= MIN_RR * risk), ladder[-1])
        rr = (target - entry) / risk
    return {
        'pair': pair, 'side': side, 'strong': strong, 'weak': weak,
        'strong_pct': strength[0]['pct'], 'weak_pct': strength[-1]['pct'],
        'entry': entry, 'stop': stop, 'target': round(target, 5),
        'target_name': target_name, 'rr': round(rr, 2),
        'based_on': bar['date'], 'levels': lv, 'order_type': 'pending',
    }


# ------------------------------------------------------------------ settling
def settle(call, bars15):
    """One finished call, from the 15-minute bars of the session after it.

    A session only counts when it actually traded: a closed market still comes
    back from the feed as a handful of flat bars, and scoring a call against
    those would mark a live call void on a Saturday. Flat bars are dropped, a
    session needs a real number of them, and the session must be over.

    Returns (result, r, note). result is win, loss, void or open."""
    after = [b for b in bars15 if b['date'] > call['based_on']]
    if not after:
        return 'open', None, 'no session after the call yet'
    session_day = after[0]['date']
    session_all = [b for b in after if b['date'] == session_day]
    if len(session_all) < 20:
        return 'open', None, 'the session after the call has barely traded'
    now = datetime.datetime.now(datetime.timezone.utc)
    if session_day == now.date().isoformat() and now.hour < 22:
        return 'open', None, 'the session after the call is still running'
    session = [b for b in session_all if b['h'] > b['l']]
    if not session:
        return 'open', None, 'no traded bars in the session after the call'
    sell = call['side'] == 'SELL'
    entry, stop, target, rr = call['entry'], call['stop'], call['target'], call['rr']
    filled = False
    for b in session:
        if not filled:
            if b['l'] <= entry <= b['h']:
                filled = True
            else:
                continue
        if sell:
            hit_stop = b['h'] >= stop
            hit_target = b['l'] <= target
        else:
            hit_stop = b['l'] <= stop
            hit_target = b['h'] >= target
        if hit_stop:                 # both in one bar counts as the stop
            return 'loss', -1.0, 'stop'
        if hit_target:
            return 'win', float(rr), 'target'
    if not filled:
        return 'void', None, 'price never reached the entry'
    last = session[-1]['c']
    risk = (stop - entry) if sell else (entry - stop)
    r = ((entry - last) if sell else (last - entry)) / risk
    return ('win' if r > 0 else 'loss'), round(r, 2), 'closed at the session close'


def settle_history(history, data_through):
    out = []
    for row in history:
        row = dict(row)
        if row.get('result') == 'open' and row.get('date', '') < data_through:
            try:
                bars15 = _get(row['pair'] + '=X', '15m', '1mo')
            except Exception as exc:                  # noqa: BLE001
                print('settle failed for %s: %s' % (row.get('date'), exc), file=sys.stderr)
                raise
            result, r, note = settle(row, bars15)
            if result != 'open':
                row['result'] = result
                row['r'] = r
                row['settled'] = note
        out.append(row)
    return out


def totals(history):
    wins = sum(1 for h in history if h.get('result') == 'win')
    losses = sum(1 for h in history if h.get('result') == 'loss')
    void = sum(1 for h in history if h.get('result') == 'void')
    played = wins + losses
    rs = [h['r'] for h in history if h.get('r') is not None]
    return {
        'played': played, 'wins': wins, 'losses': losses, 'void': void,
        'win_rate': round(wins / played, 4) if played else None,
        'total_r': round(sum(rs), 2) if rs else 0.0,
    }


# ------------------------------------------------------------------- charts
def _ar(text):
    import arabic_reshaper
    from bidi.algorithm import get_display
    return get_display(arabic_reshaper.reshape(text))


def draw_chart(bars, call, lang, path):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib import font_manager as fm

    bg, grid, ink = '#0d1117', '#1b2230', '#c9d1d9'
    red, green, gold = '#f85149', '#3fb950', '#d29922'
    ar = lang == 'ar'
    # Latin and Arabic in the same string: DejaVu covers the first, Noto Sans
    # Arabic the second, and matplotlib falls back per glyph. Without the pair
    # of them the Arabic labels lose their joins or the pair code disappears.
    for f in (FONT_REGULAR, FONT_BOLD):
        fm.fontManager.addfont(f)
    matplotlib.rcParams['font.family'] = ['DejaVu Sans', 'Noto Sans Arabic']
    fig, ax = plt.subplots(figsize=(12, 6.72), dpi=100)
    fig.patch.set_facecolor(bg)
    ax.set_facecolor(bg)
    for spine in ax.spines.values():
        spine.set_color(grid)
    ax.tick_params(colors='#8b949e', labelsize=11)
    ax.grid(True, color=grid, linewidth=.6, alpha=.55)
    ax.set_axisbelow(True)

    for i, b in enumerate(bars):
        col = green if b['c'] >= b['o'] else red
        ax.vlines(i, b['l'], b['h'], color=col, linewidth=1.1)
        lo, hi = sorted((b['o'], b['c']))
        ax.add_patch(plt.Rectangle((i - .32, lo), .64, max(hi - lo, 1e-6),
                                   facecolor=col, edgecolor=col))

    n = len(bars)
    left, right = -1, n + 1
    entry, stop, target = call['entry'], call['stop'], call['target']
    ax.axhspan(min(entry, stop), max(entry, stop), xmin=0, xmax=1, color=red, alpha=.10, zorder=0)
    ax.axhspan(min(entry, target), max(entry, target), xmin=0, xmax=1, color=green, alpha=.10, zorder=0)
    ax.hlines(entry, left, right, color=gold, linewidth=1.4, linestyles=(0, (6, 3)))
    ax.hlines(stop, left, right, color=red, linewidth=1.3, linestyles=(0, (5, 3)))
    ax.hlines(target, left, right, color=green, linewidth=1.3, linestyles=(0, (5, 3)))
    ax.set_xlim(left, right)

    # The three levels can sit within a few pips of each other, so the labels
    # are placed in columns: the price nearest the right edge, its word to the
    # left of it, on one shared centre line, and a level that would collide with
    # the one above it moves a column further left instead of overlapping.
    from matplotlib.transforms import blended_transform_factory
    blend = blended_transform_factory(ax.transAxes, ax.transData)
    ymin, ymax = ax.get_ylim()
    span = ymax - ymin
    rows = [(stop, 'STOP', stop), (entry, 'ENTRY', entry), (target, 'TARGET', target)]
    words_ar = {'STOP': 'الوقف', 'ENTRY': 'الدخول', 'TARGET': 'الهدف'}
    placed, items = [], []
    for y, key, price in sorted(rows, key=lambda r: -r[0]):
        col = 0
        while any(c == col and abs(ay - y) / span < 0.075 for c, ay in placed):
            col += 1
        placed.append((col, y))
        items.append((col, y, key, price))
    colors = {'STOP': red, 'ENTRY': gold, 'TARGET': green}
    for col, y, key, price in items:
        x = 0.995 - col * 0.19
        # Sit beside the line, not on it: the stop and the entry read above
        # their level, the target below, so no dashed line runs through a label.
        y = y + span * (0.012 if key != 'TARGET' else -0.012)
        colour = colors[key]
        ax.text(x, y, '%.5f' % price, transform=blend, color=colour, fontsize=13,
                ha='right', va='center', fontweight='bold', zorder=6,
                bbox=dict(facecolor=bg, edgecolor='none', pad=1.2))
        word = _ar(words_ar[key]) if ar else key
        ax.annotate(word, xy=(x, y), xycoords=blend, xytext=(-62, 0),
                    textcoords='offset points', color=colour, fontsize=13,
                    ha='right', va='center', fontweight='bold', zorder=6,
                    bbox=dict(facecolor=bg, edgecolor='none', pad=1.2))

    if ar:
        title = _ar({'SELL': 'بيع', 'BUY': 'شراء'}[call['side']]) + ' ' + call['pair']
        sub = _ar('المخاطرة/المكسب %s   ·   شموع يومية حتى %s   ·   الدخول عند البيفوت اليومي'
                  % ('%.2f' % call['rr'], call['based_on']))
        note = _ar('يبطل عند الوقف، أو عند إغلاق الجلسة التالية')
        ax.set_title(title, color=red if call['side'] == 'SELL' else green, fontsize=20,
                     loc='right', pad=34, fontweight='bold')
        ax.text(1.0, 1.045, sub, transform=ax.transAxes, color='#c9d1d9', fontsize=12, ha='right')
        ax.text(1.0, 1.005, note, transform=ax.transAxes, color='#8b949e', fontsize=11, ha='right')
    else:
        ax.set_title('%s %s' % (call['side'], call['pair']),
                     color=red if call['side'] == 'SELL' else green, fontsize=20, loc='left', pad=34)
        ax.text(0, 1.045, 'R:R %.2f  ·  daily candles to %s  ·  entry at the daily pivot'
                % (call['rr'], call['based_on']), transform=ax.transAxes, color='#c9d1d9', fontsize=12)
        ax.text(0, 1.005, 'invalid at the stop, or the close of the next session',
                transform=ax.transAxes, color='#8b949e', fontsize=11)

    step = max(1, n // 7)
    ax.set_xticks(list(range(0, n, step)))
    ax.set_xticklabels([bars[i]['date'][5:] for i in range(0, n, step)], fontsize=11)
    fig.tight_layout()
    fig.savefig(path, facecolor=bg, dpi=100)
    plt.close(fig)


def write_charts(call, bars, img_dir):
    from PIL import Image
    os.makedirs(img_dir, exist_ok=True)
    made = []
    for lang in ('en', 'ar'):
        png = os.path.join(img_dir, '_tmp-%s.png' % lang)
        draw_chart(bars[-45:], call, lang, png)
        im = Image.open(png).convert('RGB')
        for width in (1200, 800):
            out = os.path.join(img_dir, 'call-%s-%d.webp' % (lang, width))
            h = round(im.height * width / im.width)
            im.resize((width, h), Image.LANCZOS).save(out, 'WEBP', quality=88, method=6)
            made.append(out)
        os.remove(png)
    return made


# --------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=DATA)
    ap.add_argument('--img-dir', default=IMG_DIR)
    ap.add_argument('--no-charts', action='store_true')
    ap.add_argument('--print', action='store_true')
    args = ap.parse_args()

    daily_by_pair = {}
    for p in PAIRS:
        daily_by_pair[p] = daily(p + '=X')
        print('fetched %s: %d bars to %s' % (p, len(daily_by_pair[p]), daily_by_pair[p][-1]['date']))

    strength, data_through = strength_table(daily_by_pair)
    call = make_call(strength, daily_by_pair)
    print('strength: ' + ', '.join('%s %+0.2f' % (s['code'], s['pct']) for s in strength))
    print('call: %s %s entry %.5f stop %.5f target %.5f (%s) rr %.2f' %
          (call['side'], call['pair'], call['entry'], call['stop'], call['target'],
           call['target_name'], call['rr']))

    prev = {}
    if os.path.exists(args.out):
        with open(args.out, encoding='utf-8') as f:
            prev = json.load(f)
    history = prev.get('history') or []
    history = settle_history(history, data_through)

    # The same call is recorded once: a second run on the same completed session
    # must not append a duplicate row.
    if not any(h.get('date') == call['based_on'] for h in history):
        history.append({'date': call['based_on'], 'pair': call['pair'], 'side': call['side'],
                        'entry': call['entry'], 'stop': call['stop'], 'target': call['target'],
                        'result': 'open', 'r': None})
    else:
        for h in history:
            if h.get('date') == call['based_on'] and h.get('result') == 'open':
                h.update({'pair': call['pair'], 'side': call['side'], 'entry': call['entry'],
                          'stop': call['stop'], 'target': call['target']})
    history.sort(key=lambda h: h.get('date', ''), reverse=True)

    data = {
        # The stamp the page shows is the site's own clock, the same zone the
        # file he sent carried, not UTC: the reader is in Cairo.
        'generated_at': datetime.datetime.now(CAIRO).strftime('%Y-%m-%dT%H:%M:%S'),
        'data_through': data_through,
        'lookback_days': LOOKBACK,
        'strength': strength,
        'call': call,
        'record': totals(history),
        'history': history,
    }
    text = json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True) + '\n'
    if args.print:
        print(text)
    with open(args.out, 'w', encoding='utf-8') as f:
        f.write(text)
    print('wrote %s' % args.out)

    if not args.no_charts:
        chart_bars = daily_by_pair.get(call['pair'])
        if chart_bars is None:
            chart_bars = daily(call['pair'] + '=X')
        for p in write_charts(call, chart_bars, args.img_dir):
            print('wrote %s' % p)
    return 0


if __name__ == '__main__':
    sys.exit(main())
