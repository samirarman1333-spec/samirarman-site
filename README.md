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

## The economic calendar

    data/calendar.json               the snapshot the page renders, in UTC
    tools/fetch_calendar.py          pulls biquote.io's free feed, writes that file
    build.py --only calendar         writes docs/calendar/ and docs/ar/calendar/
    .github/workflows/calendar.yml   every 30 minutes, commits only if it changed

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
