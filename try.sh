#!/bin/sh
set -e
cd "$(dirname "$0")"
SITE="$(realpath "${1:-../bilarabiya.github.io}")"
W="${WRANGLER:-$PWD/service/node_modules/.bin/wrangler}"
KEEP="${XDG_CACHE_HOME:-$HOME/.cache}/irab-try"
export WRANGLER_SEND_METRICS=false
mkdir -p "$KEEP"
(cd "$SITE" && PUBLIC_IRAB_API=http://127.0.0.1:8792 node_modules/.bin/astro build --outDir "$SITE/node_modules/.irab-try" >/dev/null)
cd service
CI=1 "$W" d1 execute irab --local --persist-to "$KEEP/db" --file schema.sql >/dev/null
python3 -m http.server 8932 --bind 127.0.0.1 --directory "$SITE/node_modules/.irab-try" >/dev/null 2>&1 &
trap "kill $!" EXIT
echo "http://127.0.0.1:8932/irab/"
CI=1 "$W" dev --port 8792 --ip 127.0.0.1 --persist-to "$KEEP/db" --var FRESH:0 --var ORIGINS:http://127.0.0.1:8932 >/dev/null 2>&1
