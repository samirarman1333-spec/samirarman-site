#!/bin/bash
# The move, in one action. Run from the repo root.
#   bash deploy_primary.sh --dry-run   build it into a scratch directory and prove it
#   bash deploy_primary.sh --go        build it and push it to samirarman-site
#
# No copy of the repo and no edit of build.py: the address and the output
# directory are both environment overrides. The four steps are the switch, the
# build, the redirects for the old addresses, and the push.
set -e
MODE=${1:---dry-run}
PRIMARY_URL='https://samirarman1333-spec.github.io/samirarman-site'
T=$(cat /workspace/.gh-token)
OUT=${OUT_DIR:-/tmp/deploy-docs}

echo "1. build the whole site for the primary address, into $OUT"
rm -rf "$OUT"
SITE_URL="$PRIMARY_URL" DIST_DIR="$OUT" python3 build.py > /tmp/deploy-build.log 2>&1
echo "   built $(find "$OUT" -name '*.html' | wc -l) pages"

echo "2. write a redirect page for every old address"
python3 tools/make_redirects.py "$PRIMARY_URL" "$OUT"

echo "3. check the output"
echo -n "   files still naming the old address: "
grep -rl "samirarman-site-2" "$OUT" | wc -l
echo -n "   files naming the primary address: "
grep -rl "samirarman1333-spec.github.io/samirarman-site/" "$OUT" | wc -l
echo -n "   redirect pages: "
ls "$OUT"/ea/*.html | wc -l
echo -n "   sitemap entries: "
grep -c "<loc>" "$OUT/sitemap.xml"
echo -n "   pages missing a closing tag: "
for f in $(find "$OUT" -name '*.html'); do
  grep -q "</html>" "$f" || echo "$f"
done | wc -l

if [ "$MODE" != "--go" ]; then
  echo "dry run finished. Nothing pushed. The built tree is in $OUT"
  exit 0
fi

echo "4. put it on samirarman-site, keeping that repo's history"
rm -rf /tmp/deploy-old
git clone -q "https://x-access-token:$T@github.com/samirarman1333-spec/samirarman-site.git" /tmp/deploy-old
cd /tmp/deploy-old
git rm -rq . > /dev/null
cp -a "$OUT"/. .
git add -A
git -c user.name="Instinct" -c user.email="agent@instinct.local" \
  commit -q -m "The new site replaces the old build at this address"
git push -q origin HEAD:main
echo "pushed $(git log --oneline -1)"
