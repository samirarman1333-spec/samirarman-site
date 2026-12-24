# Working notes

Things learned the hard way, so the next run does not have to.

## Arabic pages sit one level deeper

Every page under `/ar/` is one directory deeper than its English twin, so every
relative asset path on it takes one more `../`.

- English EA page: `build_ea_v4('en', 2, ea)`
- Arabic EA page: `build_ea_v4('ar', 3, ea)`

Building an Arabic page at depth 2 produces a page with no stylesheet and a
broken cover. It looks fine in a diff and broken on a phone. Check the depth
before rebuilding, and look at the rendered page afterwards.

## "Verified live" means verified with a cache-buster

GitHub Pages can finish building a commit while its CDN still serves the
previous HTML. A fetch without a query string can show the old page minutes
after the deploy went green.

Fetch `.../page/?v=$(date +%s)` and check for the new content. If the check
matters, also confirm the file on `main` matches the local file
(`git hash-object` against the API's `sha`), and that the Pages build's commit
is the one we pushed.

## EA videos

- A page carries a video only when Samir recorded it and it is on his channel
  (`@samrarman`) or on the product's own MQL5 listing. No invented video, no
  reused clip, no placeholder.
- `data/eas-video.json` maps slug to YouTube id. `data/ea-finished.json` holds
  `video` and `poster` for a finished page.
- The poster is the video's own thumbnail, never the EA cover: crop the black
  bars off `maxresdefault.jpg` (fall back to `sddefault`, then `hqdefault`),
  scale to 720 high, centre on a 1280x720 black canvas, save as WebP into
  `assets/img/ea-video/<slug>.webp`, then `build.copy_assets()`.
- Check the embed actually plays, not just that the id resolves: load the live
  page, click the facade, and look at the player.

## Settings tables

- The MQL5 listing is the source, not the copy in Samir's repo.
- Input names are byte-identical to the listing; explanations are translated.
- A product whose listing publishes only a "Recommended settings" block gets a
  Setting / Value table under that heading, with his labels and values as
  printed, no unit converted and no missing value filled in.
- No backtest section and no performance figures.

## Publishing

- Pages serves `/docs`. A change to `assets/` is not live until
  `build.copy_assets()` runs and `docs/assets` is committed too.
- A full `build.py` run wipes `docs/`. Rebuild single pages instead:
  `setattr(build, '_PAGE', path); build.write(path, build.build_ea_v4(...))`.
- The remote often moves (the refresh workflow commits snapshots). Push with
  the pattern: commit, `git stash -u`, `git pull --rebase`, push, `git stash pop`.
  If the rebase stops, `GIT_EDITOR=true git rebase --continue` finishes it.
