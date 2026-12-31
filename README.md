# Samir Arman - new site

Static files. No framework, no build service, no backend.

    data/site.json          every word, in English and Arabic
    data/eas.json           the 35 expert advisors
    data/strategies/*.json  one file per strategy
    build.py                writes docs/ from the data
    docs/                   the site, committed; GitHub Pages serves this folder

## Adding a strategy

Copy data/strategies/hedging-basket.json, change the words, run python3 build.py,
commit. The strategies index, the page, the language switch and the video player
all follow from that one file.

## Adding an EA

Add one entry to data/eas.json and a 200x200 image at assets/img/<slug>-logo.webp,
run python3 tools/plates.py then python3 build.py.

## Finishing an EA page

Samir's rule: a page is finished when its cover is made, and a finished page is
the short description, the settings explanation, the MQL5 link and the video,
and nothing else. The page reads two data files, so finishing the next one is a
data entry, not new markup:

    data/ea-settings.json   his own settings text, pulled from the MQL5
                            description by python3 tools/extract_settings.py
                            (all 33 products that have such a section)
    data/ea-finished.json   the pages that are finished, with the video id and
                            the local poster for each

To finish a page: add its slug to data/ea-finished.json with its video id, run
python3 tools/make_poster.py --all (it crops the video's thumbnail to 16:9, so
no letterbox bars show), then run python3 build.py.
The settings table and the video appear on that page in both languages and
nowhere else. data/ea-videos-all.json records the video id of every product, as
scraped from its MQL5 page.

## The economic calendar

    data/calendar.json               the snapshot the page renders, in UTC
    tools/fetch_calendar.py          pulls biquote.io's free feed, writes that file
    build.py --only calendar         writes docs/calendar/ and docs/ar/calendar/
    .github/workflows/refresh.yml    the refresh job, one commit only if something changed

The snapshot is baked into the markup, so a visitor never requests the JSON and
never calls a third party: one local stylesheet, one inline script, nothing
else. The browser does two things only, turns each UTC instant into the
reader's own clock and groups the rows into the reader's own days. If the fetch
fails the Action fails, the last good snapshot stays, and the page's "fetched"
stamp stops moving.

## Rules this build keeps

- Every path is relative, so docs/ can be copied to another address without a rewrite.
- Nothing from YouTube is requested until the visitor presses play.
- The request path is a Telegram deep link with the message written out: what the visitor sees is what gets sent.
- Prices always carry their currency, in both languages.
- Arabic is a real right-to-left layout, not a translation bolted on.
