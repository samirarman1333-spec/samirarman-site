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

## Rules this build keeps

- Every path is relative, so docs/ can be copied to another address without a rewrite.
- Nothing from YouTube is requested until the visitor presses play.
- The request path is a Telegram deep link with the message written out: what the visitor sees is what gets sent.
- Prices always carry their currency, in both languages.
- Arabic is a real right-to-left layout, not a translation bolted on.
