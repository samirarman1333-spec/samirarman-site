#!/bin/bash
# The move, in one action. Run from the repo root.
#   bash deploy_primary.sh --dry-run     build it in a scratch copy and prove it
#   bash deploy_primary.sh --go          build it and push it to samirarman-site
#
# It does four things: points every absolute URL at the primary address, rebuilds
# the whole site, writes a redirect page for every old .html address, and puts
# the result on the old repo's main branch at the root, where Pages already
# serves from. Nothing is pushed without --go.
set -e
MODE=${1:---dry-run}
PRIMARY_URL='https://samirarman1333-spec.github.io/samirarman-site'
T=$(cat /workspace/.gh-token)
WORK=$(mktemp -d)

echo "1. copy the repo to $WORK and point it at the primary address"
cp -a . "$WORK/site"
cd "$WORK/site"
python3 - <<'PY'
import io
p = 'build.py'
s = io.open(p, encoding='utf-8').read()
old = "SITE_URL = 'https://samirarman1333-spec.github.io/samirarman-site-2'"
new = "SITE_URL = 'https://samirarman1333-spec.github.io/samirarman-site'"
assert s.count(old) == 1, 'SITE_URL line not found'
io.open(p, 'w', encoding='utf-8').write(s.replace(old, new))
print('   SITE_URL switched')
PY

echo "2. rebuild the whole site"
python3 build.py > /tmp/deploy-build.log 2>&1 && echo "   built $(find docs -name '*.html' | wc -l) pages"

echo "3. write the redirects for the old addresses"
python3 tools/make_redirects.py "$PRIMARY_URL" docs

echo "4. check the output"
echo -n "   files still naming site-2: "
grep -rl "site-2" docs | grep -v "docs/ea/[a-z0-9-]*\.html" | wc -l
echo -n "   files naming the primary address: "
grep -rl "samirarman-site/" docs | wc -l
echo -n "   redirect stubs: "
ls docs/ea/*.html | wc -l

if [ "$MODE" != "--go" ]; then
  echo "dry run: nothing pushed. The built tree is in $WORK/site/docs"
  exit 0
fi

echo "5. put it on samirarman-site, keeping that repo's history"
cd "$WORK"
git clone -q "https://x-access-token:$T@github.com/samirarman1333-spec/samirarman-site.git" old
cd old
git rm -rq . >/dev/null
cp -a ../site/docs/. .
git add -A
git -c user.name="Instinct" -c user.email="agent@instinct.local" \
  commit -q -m "The new site replaces the old build at this address"
git push -q origin HEAD:main
echo "pushed $(git log --oneline -1)"
