#!/usr/bin/env python3
"""Fetch the free economic calendar and write the snapshot the site renders.

Source: https://biquote.io/api/calendar  (no key, no auth, CORS open)
Terms:  https://biquote.io/terms  (commercial display, caching and derived
        products allowed; reselling the raw feed is not; no SLA)

Run by the calendar job in .github/workflows/refresh.yml. On any failure it
exits non-zero and leaves the previous file untouched, so the page keeps the
last good snapshot and its "fetched" stamp stops moving.

The snapshot is timezone-neutral: every event keeps its UTC instant, and no
day grouping is baked in. The page groups the events into days in the
reader's own zone, in the browser, so a reader in New York and a reader in
Cairo each see their own Wednesday.

    python tools/fetch_calendar.py --out data/calendar.json

With --events data/calendar_events.json it also refreshes the past prints of
the series that have a detail page, from

    https://biquote.io/api/calendar/{eventId}/history

into data/calendar_history.json. That file is refreshed at most every
--history-max-age-hours hours, so twenty series cost twenty requests a few
times a day, not twenty every half hour. A series that fails to fetch keeps
the prints already stored; the job does not fail over it.
"""
import argparse
import datetime as dt
import json
import os
import sys
import tempfile
import urllib.error
import urllib.request

URL = 'https://biquote.io/api/calendar'
TERMS = 'https://biquote.io/terms'
UA = 'samirarman-site/1.0 (+https://samirarman1333-spec.github.io/samirarman-site-2/)'

# How much of the past to keep. Enough that a reader whose clock is a few
# hours behind UTC still has their whole "today" on the page; the browser
# drops the rows that are behind the reader's own today.
LOOK_BACK = dt.timedelta(hours=26)
LOOK_AHEAD = dt.timedelta(days=7)


def fmt(v, e):
    """Format one figure using the feed's own unit / multiplier / digits."""
    if v is None:
        return None
    d = e.get('digits') or 0
    u, m = e.get('unit'), e.get('multiplier')
    if u == 'percent':
        return f'{v:.{d}f}%'
    if u in ('currency', 'usd'):
        if m == 'billions':
            return f'${v:,.{d}f}B'
        if m == 'millions':
            return f'${v:,.{d}f}M'
        if m == 'thousands':
            return f'${v:,.{d}f}K'
        return f'${v:,.{d}f}'
    if m == 'thousands':
        return f'{v:,.0f}K' if d == 0 else f'{v:,.{d}f}K'
    if m == 'millions':
        if u == 'barrel':
            return f'{v:.2f}M bbl'
        return f'{v * 1000:,.0f}K' if abs(v) < 5 else f'{v:,.2f}M'
    if m == 'billions':
        if u == 'cubicfeet':
            return f'{v:,.0f}B cf'
        return f'{v:,.{d}f}B'
    if u == 'rig':
        return f'{v:,.0f}'
    if u == 'position':
        return f'{v:,.{d}f}K'
    return f'{v:,.{d}f}' if d else f'{v:,.0f}'


def get(url, tries=3):
    last = None
    for i in range(tries):
        req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': 'application/json'})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                if r.status != 200:
                    raise RuntimeError(f'HTTP {r.status}')
                return json.loads(r.read().decode('utf-8'))
        except (urllib.error.URLError, urllib.error.HTTPError, ValueError, RuntimeError) as exc:
            last = exc
            if i < tries - 1:
                import time
                time.sleep(5 * (i + 1))
    raise RuntimeError(f'fetch failed: {last}')


def build(rows, now):
    if not isinstance(rows, list):
        raise RuntimeError('feed did not return a list')
    start = now - LOOK_BACK
    end = now + LOOK_AHEAD

    kept = []
    for e in rows:
        if not isinstance(e, dict) or 'time' not in e:
            continue
        if e.get('type') == 'holiday':
            continue
        try:
            t = dt.datetime.fromisoformat(e['time'].replace('Z', '+00:00'))
        except ValueError:
            continue
        if not (start <= t < end):
            continue
        kept.append({
            'utc': t.astimezone(dt.timezone.utc).isoformat().replace('+00:00', 'Z'),
            'cur': e.get('currency') or '',
            'name': e.get('name') or '',
            'imp': e.get('importance') or 'low',
            'actual': fmt(e.get('actual'), e),
            'forecast': fmt(e.get('forecast'), e),
            'previous': fmt(e.get('previous'), e),
            'revised': fmt(e.get('revisedPrevious'), e),
            'a': e.get('actual'), 'f': e.get('forecast'), 'p': e.get('previous'),
            'released': e.get('actual') is not None,
            'source': e.get('sourceUrl') or '',
            'id': e.get('eventId') or '',
        })
    if not kept:
        raise RuntimeError('no events in the window — refusing to overwrite the snapshot')
    kept.sort(key=lambda r: r['utc'])

    counts = {k: sum(1 for r in kept if r['imp'] == k) for k in ('high', 'medium', 'low', 'none')}
    shown = [r for r in kept if r['imp'] in ('high', 'medium')]

    return {
        'fetched_at': now.isoformat().replace('+00:00', 'Z'),
        'fetched_label': now.strftime('%-H:%M GMT, %-d %B %Y'),
        'source': URL,
        'terms': TERMS,
        'counts': counts,
        'shown': len(shown),
        'released': sum(1 for r in shown if r['released']),
        'events': kept,
    }


def row(e):
    """One feed record, reduced to the shape both files share."""
    t = dt.datetime.fromisoformat(e['time'].replace('Z', '+00:00'))
    return {
        'utc': t.astimezone(dt.timezone.utc).isoformat().replace('+00:00', 'Z'),
        'id': e.get('eventId') or '',
        'actual': fmt(e.get('actual'), e),
        'forecast': fmt(e.get('forecast'), e),
        'previous': fmt(e.get('previous'), e),
        'revised': fmt(e.get('revisedPrevious'), e),
        'a': e.get('actual'), 'f': e.get('forecast'), 'p': e.get('previous'),
        'released': e.get('actual') is not None,
        'source': e.get('sourceUrl') or '',
    }


def load_json(path):
    try:
        with open(path, encoding='utf-8') as fh:
            return json.load(fh)
    except (FileNotFoundError, ValueError):
        return None


def series_url(base, event_id):
    from urllib.parse import quote
    root = base.rsplit('/calendar', 1)[0] + '/calendar'
    return f'{root}/{quote(event_id, safe="")}/history'


def refresh_history(events_path, out_path, base, now, max_age_hours, per_series=12):
    """Past prints for the series that have a detail page. Old file wins on error."""
    curated = load_json(events_path)
    if not curated or not curated.get('events'):
        print('no curated events; history left alone', file=sys.stderr)
        return None
    ids = [e['id'] for e in curated['events'] if e.get('id')]
    old = load_json(out_path) or {}
    stamp = old.get('fetched_at')
    if stamp:
        age = now - dt.datetime.fromisoformat(stamp.replace('Z', '+00:00'))
        have = set((old.get('series') or {}).keys())
        if age < dt.timedelta(hours=max_age_hours) and set(ids) <= have:
            print(f'history is {age} old, keeping it')
            return None

    series = dict(old.get('series') or {})
    nxt = dict(old.get('next') or {})
    got, failed = 0, []
    for eid in ids:
        try:
            rows = get(series_url(base, eid))
            if not isinstance(rows, list):
                raise RuntimeError('not a list')
            rows = [row(e) for e in rows if isinstance(e, dict) and e.get('time')]
            # The first scheduled print ahead is worth keeping: for a monthly
            # series it is the only place the next date exists outside the
            # seven day window of the snapshot. "No actual" is not the same as
            # "still ahead": the feed also returns past prints it never filled
            # in, and the earliest of those would win the sort, then be dropped
            # by the expiry sweep below, leaving the page with no next date at
            # all while a real one sat further down the list.
            ahead = sorted((r for r in rows
                            if not r['released']
                            and dt.datetime.fromisoformat(r['utc'].replace('Z', '+00:00')) > now),
                           key=lambda r: r['utc'])
            if ahead:
                nxt[eid] = {'utc': ahead[0]['utc'], 'forecast': ahead[0]['forecast']}
            rows = [r for r in rows if r['released']]
            # The endpoint returns three released prints per series, so a print
            # that falls out of its window would be lost. Keep what we already
            # hold and add what is new: the table fills to six and then twelve.
            seen = {r['utc'] for r in rows}
            rows += [r for r in (series.get(eid) or []) if r['utc'] not in seen]
            rows.sort(key=lambda r: r['utc'], reverse=True)
            series[eid] = rows[:per_series]
            got += 1
        except Exception as exc:                    # keep what we already have
            failed.append(f'{eid}: {exc}')
    if failed:
        print('history: %d ok, %d kept from the old file (%s)'
              % (got, len(failed), '; '.join(failed[:3])), file=sys.stderr)
    # A stored next date is only rewritten when the series reports a print ahead
    # of it. A series that has gone quiet would otherwise carry a date that has
    # already passed, which the page would print as "next".
    for eid in list(nxt):
        try:
            if dt.datetime.fromisoformat(nxt[eid]['utc'].replace('Z', '+00:00')) <= now:
                del nxt[eid]
        except Exception:
            del nxt[eid]
    if not got and not old.get('series'):
        return None
    return {
        'fetched_at': now.isoformat().replace('+00:00', 'Z'),
        'source': series_url(base, '{eventId}'),
        'series': series,
        'next': nxt,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='data/calendar.json')
    ap.add_argument('--url', default=URL)
    ap.add_argument('--events', default='data/calendar_events.json')
    ap.add_argument('--history-out', default='data/calendar_history.json')
    ap.add_argument('--history-max-age-hours', type=int, default=6)
    args = ap.parse_args()

    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    try:
        model = build(get(args.url), now)
    except Exception as exc:                       # keep the last good snapshot
        print(f'calendar snapshot failed: {exc}', file=sys.stderr)
        return 1

    d = os.path.dirname(os.path.abspath(args.out))
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=d, suffix='.tmp')
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        json.dump(model, f, ensure_ascii=False, indent=1)
        f.write('\n')
    os.replace(tmp, args.out)
    print(f'wrote {args.out}: {model["shown"]} shown, {model["counts"]["high"]} high impact')

    if os.path.exists(args.events):
        hist = refresh_history(args.events, args.history_out, args.url, now,
                               args.history_max_age_hours)
        if hist:
            d = os.path.dirname(os.path.abspath(args.history_out))
            fd, tmp = tempfile.mkstemp(dir=d, suffix='.tmp')
            with os.fdopen(fd, 'w', encoding='utf-8') as f:
                json.dump(hist, f, ensure_ascii=False, indent=1)
                f.write('\n')
            os.replace(tmp, args.history_out)
            print('wrote %s: %d series' % (args.history_out, len(hist['series'])))
    return 0


if __name__ == '__main__':
    sys.exit(main())
