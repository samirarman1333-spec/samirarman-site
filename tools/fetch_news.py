#!/usr/bin/env python3
"""Fetch the news section's sources and write the snapshot the site renders.

Five sources, and only these five. Each one is free AND permits republication
on a site that sells products:

  * US Federal Reserve Board press releases (RSS, public domain)
  * European Central Bank press releases (reuse permitted with attribution)
  * US Bureau of Labor Statistics (public domain; used for the numbers, not
    as a headline feed)
  * GDELT DOC 2.0 (headline, source domain and link only)
  * Global Voices Arabic (CC BY, attribution)

WHAT MAY BE STORED: the headline exactly as published, the issuing body or
publication as plain text, the publication time, and the link to the original.
Nothing else. No summary, no excerpt, no body text, no image, no translation.
A translated or trimmed headline is a modification, so the headline is copied
character for character, leading and trailing spaces aside.

DO NOT ADD Google News RSS in any form, and do not add any publisher's RSS
(Kitco, FXStreet, Reuters, BBC, and the rest). Their terms bar republication
on a commercial site. An MIT licence on a scraper covers the code, never the
articles it copies.

Every source is fetched independently. A source that fails is recorded as
failed and left out; it never stops the others and it never fails the job,
except when every source fails, in which case the previous snapshot is kept.

    python tools/fetch_news.py --out data/news.json
"""
import argparse
import datetime as dt
import email.utils
import hashlib
import json
import os
import sys
import tempfile
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

UA = 'samirarman-site/1.0 (+https://samirarman1333-spec.github.io/samirarman-site-2/)'

FED_ALL = 'https://www.federalreserve.gov/feeds/press_all.xml'
FED_MONETARY = 'https://www.federalreserve.gov/feeds/press_monetary.xml'
ECB_PRESS = 'https://www.ecb.europa.eu/rss/press.html'
GV_AR = 'https://ar.globalvoices.org/feed/'
GDELT = ('https://api.gdeltproject.org/api/v2/doc/doc'
         '?query=%28markets%20OR%20economy%20OR%20inflation%20OR%20%22central%20bank%22%29'
         '%20sourcelang%3Aenglish&mode=artlist&format=json&maxrecords=20'
         '&sort=datedesc&timespan=1d')
BLS = 'https://api.bls.gov/publicAPI/v2/timeseries/data/'

# Series used for the numbers strip. Value as published; the label is ours.
BLS_SERIES = [
    ('LNS14000000', 'Unemployment rate', 'معدل البطالة', 'percent'),
    ('CES0500000003', 'Average hourly earnings', 'متوسط الأجر بالساعة', 'usd'),
    ('CUUR0000SA0', 'Consumer price index', 'مؤشر أسعار المستهلك', 'index'),
]
BLS_MAX_AGE = dt.timedelta(hours=6)   # the API allows 25 calls a day per IP

WINDOW_OFFICIAL = dt.timedelta(days=14)
WINDOW_GV = dt.timedelta(days=14)
WINDOW_GDELT = dt.timedelta(days=2)
CAP = {'fed': 10, 'ecb': 10, 'gv': 12, 'gdelt': 12}


def log(msg):
    print(msg, file=sys.stderr)


def get(url, data=None, timeout=30, tries=1, wait=6, accept='application/xml', ctype=None):
    """GET with a small backoff. Returns bytes, raises RuntimeError on failure."""
    last = None
    for i in range(tries):
        headers = {'User-Agent': UA, 'Accept': accept}
        if ctype:
            headers['Content-Type'] = ctype
        req = urllib.request.Request(url, data=data, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                if r.status != 200:
                    raise RuntimeError('HTTP %d' % r.status)
                return r.read()
        except (urllib.error.URLError, urllib.error.HTTPError, ValueError, RuntimeError) as exc:
            last = exc
            if i < tries - 1:
                time.sleep(wait * (i + 1))
    raise RuntimeError(str(last))


def iso(d):
    return d.astimezone(dt.timezone.utc).replace(microsecond=0).isoformat().replace('+00:00', 'Z')


def parse_date(raw):
    if not raw:
        return None
    try:
        d = email.utils.parsedate_to_datetime(raw.strip())
    except (TypeError, ValueError):
        return None
    if d is None:
        return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=dt.timezone.utc)
    return d.astimezone(dt.timezone.utc)


def clean_url(url):
    """One slash after the host. The ECB feed ships double slashes."""
    u = (url or '').strip()
    if u.startswith('https://'):
        rest = u[len('https://'):]
        host, _, path = rest.partition('/')
        u = 'https://' + host + '/' + path.lstrip('/')
    return u


def item(source, headline, publisher, url, when, lang='en', author='', domain=''):
    h = ' '.join((headline or '').split())
    u = clean_url(url)
    if not h or not u:
        return None
    return {
        'id': hashlib.sha1(u.encode('utf-8')).hexdigest()[:16],
        'source': source,
        'headline': h,
        'publisher': publisher,
        'author': ' '.join((author or '').split()),
        'domain': domain,
        'url': u,
        'published_at': iso(when) if when else None,
        'lang': lang,
    }


def rss_items(raw):
    root = ET.fromstring(raw)
    ch = root.find('channel')
    if ch is None:
        raise RuntimeError('no channel in feed')
    out = []
    for it in ch.findall('item'):
        d = {c.tag.split('}')[-1]: (c.text or '') for c in it}
        out.append(d)
    return out


def fetch_fed(now):
    items, seen = [], set()
    for url in (FED_ALL, FED_MONETARY):
        for d in rss_items(get(url)):
            u = clean_url(d.get('link') or d.get('guid'))
            if not u or u in seen:
                continue
            seen.add(u)
            when = parse_date(d.get('pubDate'))
            if not when or when < now - WINDOW_OFFICIAL:
                continue
            items.append(item('fed', d.get('title'), 'Federal Reserve Board', u, when))
    items = [i for i in items if i]
    items.sort(key=lambda i: i['published_at'], reverse=True)
    return items[:CAP['fed']]


def fetch_ecb(now):
    items = []
    for d in rss_items(get(ECB_PRESS)):
        u = clean_url(d.get('link') or d.get('guid'))
        # press releases only: /press/pr/. The feed also carries speeches and
        # interviews, which are not what this section says it carries.
        if '/press/pr/' not in u:
            continue
        when = parse_date(d.get('pubDate'))
        if not when or when < now - WINDOW_OFFICIAL:
            continue
        items.append(item('ecb', d.get('title'), 'European Central Bank', u, when))
    items = [i for i in items if i]
    items.sort(key=lambda i: i['published_at'], reverse=True)
    return items[:CAP['ecb']]


def fetch_gv(now):
    items = []
    for d in rss_items(get(GV_AR)):
        u = clean_url(d.get('link'))
        when = parse_date(d.get('pubDate'))
        if not when or when < now - WINDOW_GV:
            continue
        items.append(item('gv', d.get('title'), 'Global Voices', u, when,
                          lang='ar', author=d.get('creator') or ''))
    items = [i for i in items if i]
    items.sort(key=lambda i: i['published_at'], reverse=True)
    return items[:CAP['gv']]


def fetch_gdelt(now):
    """Headline, source domain and link. The API returns a social image and a
    snippet with each article; neither is stored and neither reaches a page."""
    raw = get(GDELT, tries=3, wait=7, accept='application/json')
    data = json.loads(raw.decode('utf-8', 'replace'))
    items = []
    for a in data.get('articles', []):
        when = None
        s = (a.get('seendate') or '').strip()
        if s:
            try:
                when = dt.datetime.strptime(s, '%Y%m%dT%H%M%SZ').replace(tzinfo=dt.timezone.utc)
            except ValueError:
                when = None
        if when and when < now - WINDOW_GDELT:
            continue
        items.append(item('gdelt', a.get('title'), a.get('domain') or '', a.get('url'),
                          when, domain=a.get('domain') or ''))
    items = [i for i in items if i]
    items.sort(key=lambda i: i['published_at'] or '', reverse=True)
    return items[:CAP['gdelt']]


def fetch_bls(previous):
    """The numbers, not headlines. Reused for six hours: the API allows 25
    calls a day from one address and a runner's address is shared."""
    if previous and previous.get('ok'):
        try:
            at = dt.datetime.fromisoformat(previous['fetched_at'].replace('Z', '+00:00'))
        except (KeyError, ValueError):
            at = None
        if at and dt.datetime.now(dt.timezone.utc) - at < BLS_MAX_AGE:
            return previous, 'reused'
    body = json.dumps({
        'seriesid': [s[0] for s in BLS_SERIES],
        'startyear': str(dt.date.today().year - 1),
        'endyear': str(dt.date.today().year),
    }).encode('utf-8')
    data = json.loads(get(BLS, data=body, tries=3, wait=6,
                          accept='application/json',
                          ctype='application/json').decode('utf-8', 'replace'))
    if data.get('status') != 'REQUEST_SUCCEEDED':
        raise RuntimeError('BLS status %s' % data.get('status'))
    got = {s.get('seriesID'): s.get('data') or [] for s in data['Results']['series']}
    out = []
    for sid, en, ar, unit in BLS_SERIES:
        rows = [r for r in got.get(sid, []) if r.get('period') != 'M13' and r.get('value')]
        if not rows:
            continue
        r = rows[0]
        out.append({
            'id': sid, 'label_en': en, 'label_ar': ar, 'unit': unit,
            'value': r['value'], 'year': r['year'],
            'month': int(r['period'][1:]) if r['period'][:1] == 'M' else None,
        })
    if not out:
        raise RuntimeError('BLS returned no data points')
    return {'ok': True, 'fetched_at': iso(dt.datetime.now(dt.timezone.utc)),
            'source': BLS, 'series': out}, 'fetched'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='data/news.json')
    args = ap.parse_args()

    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    previous = None
    try:
        with open(args.out, encoding='utf-8') as fh:
            previous = json.load(fh)
    except (FileNotFoundError, ValueError):
        previous = None

    jobs = [('fed', fetch_fed), ('ecb', fetch_ecb), ('gv', fetch_gv), ('gdelt', fetch_gdelt)]
    sources, items = {}, []
    for name, fn in jobs:
        try:
            got = fn(now)
            sources[name] = {'ok': True, 'items': len(got), 'error': None}
            items.extend(got)
            log('%-6s ok, %d items' % (name, len(got)))
        except Exception as exc:                    # one source never sinks the rest
            sources[name] = {'ok': False, 'items': 0, 'error': str(exc)[:200]}
            log('%-6s FAILED: %s' % (name, exc))

    bls, how = (None, 'skipped')
    try:
        bls, how = fetch_bls((previous or {}).get('bls'))
        log('bls    %s' % how)
    except Exception as exc:
        log('bls    FAILED: %s' % exc)
        if previous and previous.get('bls'):
            bls = previous['bls']
            how = 'kept previous'

    if not items:
        # Nothing came back at all: keep the last good snapshot and fail loudly.
        log('no source returned anything; leaving %s untouched' % args.out)
        return 1

    items.sort(key=lambda i: i['published_at'] or '', reverse=True)
    model = {
        'fetched_at': iso(now),
        'sources': sources,
        'bls': bls,
        'bls_state': how,
        'counts': {k: sum(1 for i in items if i['source'] == k) for k in ('fed', 'ecb', 'gv', 'gdelt')},
        'items': items,
    }

    d = os.path.dirname(os.path.abspath(args.out))
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=d, suffix='.tmp')
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        json.dump(model, f, ensure_ascii=False, indent=1)
        f.write('\n')
    os.replace(tmp, args.out)
    log('wrote %s: %d items' % (args.out, len(items)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
