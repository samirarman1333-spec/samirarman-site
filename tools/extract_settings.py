#!/usr/bin/env python3
"""Pull the settings section out of each product's own MQL5 description.

Samir wrote these explanations himself, in the description of every product on
MQL5 Market. The site shows them as a table, so this script reads that section
out of the copy already saved in data/eas.json (his text, unchanged) and writes
data/ea-settings.json:

    {"<slug>": {"heading": "...", "rows": [{"group": "...", "name": "...",
                                            "desc": "..."}]}}

Nothing is rewritten, summarised or invented. A product whose description has
no settings section gets no entry at all, and the page then shows no table.

    python tools/extract_settings.py

The shapes his descriptions use, and all of them are handled here:

    <p><strong>Lot1</strong> (default 0.01)</p><p>What it does.</p>
    <p>Lot1: what it does.</p>
    <p>Lot1 = 0.01<br/>What it does.</p>
    <p><strong>Risk management</strong></p><ul><li>Lot1: what it does.</li></ul>
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

HEAD_RE = re.compile(r'<h([1-6])[^>]*>(.*?)</h\1>', re.S | re.I)
# a heading counts as the settings section if it says so; "Recommended Settings"
# is a suggested configuration, not an explanation, and is left out on purpose
SECTION_RE = re.compile(r'^(parameters and settings|inputs and settings|settings|'
                        r'input parameters|\d+\.\s*input parameters)', re.I)


def plain(s):
    s = re.sub(r'<br\s*/?>', '\x00', s, flags=re.I)
    s = re.sub(r'<[^>]+>', '', s)
    s = s.replace('&nbsp;', ' ').replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')
    return s.replace('\x00', '\n').strip()


def blocks(html):
    """Yield ('h', text), ('p', raw) and ('li', raw) in document order."""
    pos = 0
    pat = re.compile(r'<(h[1-6]|p|li)\b[^>]*>(.*?)</\1>', re.S | re.I)
    for m in pat.finditer(html):
        tag = m.group(1).lower()
        if tag.startswith('h'):
            yield ('h', plain(m.group(2)))
        else:
            yield (tag, m.group(2))


def split_name_desc(raw):
    """A parameter block: name on one line, what it does after it."""
    txt = plain(raw)
    if not txt:
        return None
    if '\n' in txt:                      # Name = value <br/> what it does
        head, rest = txt.split('\n', 1)
        rest = rest.strip()
        if head and rest:
            return head.strip(), rest
        txt = head.strip()
    m = re.match(r'^([^:]{2,60}):\s+(.+)$', txt, re.S)   # Name: what it does
    if m and not m.group(1).strip().endswith('.'):
        return m.group(1).strip(), m.group(2).strip()
    return None


def extract(desc_html):
    heads = [(m.start(), m.end(), plain(m.group(2)), int(m.group(1)))
             for m in HEAD_RE.finditer(desc_html)]
    start = None
    for i, (_, _, text, _) in enumerate(heads):
        if SECTION_RE.match(text.strip()):
            start = i
            break
    if start is None:
        return None
    _, body_start, heading, level = heads[start]
    # the section runs to the next heading of the same rank or higher; anything
    # below that is one of its own groups (Money Management, Basket Exits, ...)
    body_end = len(desc_html)
    for s, _, _, lvl in heads[start + 1:]:
        if lvl <= level:
            body_end = s
            break
    body = desc_html[body_start:body_end]

    rows = []
    group = ''
    pending = None          # a bold line: a group heading, or a name waiting for its text
    bl = list(blocks(body))
    i = 0
    while i < len(bl):
        kind, raw = bl[i]
        nxt = bl[i + 1][0] if i + 1 < len(bl) else None
        if kind == 'h':
            group = plain(raw)
            pending = None
            i += 1
            continue
        txt = plain(raw)
        if not txt:
            i += 1
            continue
        if kind == 'li':
            if pending:                      # a group heading over a list
                group = pending
                pending = None
            pair = split_name_desc(raw)
            if pair:
                rows.append({'group': group, 'name': pair[0], 'desc': pair[1]})
            i += 1
            continue
        only_bold = re.match(r'^\s*<strong>(.*?)</strong>\s*(\([^)]*\))?\s*$', raw, re.S | re.I)
        if only_bold and not pending:
            if nxt == 'li':                  # "Risk management" over its own list
                group = txt
            else:
                pending = txt
            i += 1
            continue
        if pending:
            rows.append({'group': group, 'name': pending, 'desc': txt})
            pending = None
            i += 1
            continue
        pair = split_name_desc(raw)
        if pair:
            rows.append({'group': group, 'name': pair[0], 'desc': pair[1]})
            i += 1
            continue
        if nxt == 'li':
            # "Name = value" with its detail in a list, or a group line over a
            # list of name: description pairs
            j = i + 1
            parts = []
            while j < len(bl) and bl[j][0] == 'li':
                parts.append(plain(bl[j][1]))
                j += 1
            is_input = ('=' in txt or '_' in txt) and not txt.endswith(':')
            if parts and (is_input or not split_name_desc(bl[i + 1][1])):
                rows.append({'group': group, 'name': txt, 'desc': ' '.join(parts)})
                i = j
                continue
            if parts:
                group = txt.rstrip(':').strip()
                i += 1
                continue
        i += 1                          # anything else is prose: intro, closing note
    return {'heading': heading, 'rows': rows}


def main():
    eas = json.load(open(os.path.join(ROOT, 'data/eas.json'), encoding='utf-8'))
    out = {}
    for ea in eas:
        got = extract(ea['desc_en_html'])
        if got and got['rows']:
            out[ea['slug']] = got
    path = os.path.join(ROOT, 'data/ea-settings.json')
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write('\n')
    missing = [ea['slug'] for ea in eas if ea['slug'] not in out]
    print('%d of %d products have a settings table' % (len(out), len(eas)))
    print('rows per product: ' + ', '.join('%s=%d' % (k, len(v['rows'])) for k, v in sorted(out.items())))
    if missing:
        print('no settings section: ' + ', '.join(missing))
    return 0


if __name__ == '__main__':
    sys.exit(main())
