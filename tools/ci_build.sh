#!/bin/sh
# The build command for Cloudflare (Workers Builds > Settings > Build > Build command: sh tools/ci_build.sh).
# Builds the archive pages from content/ before `npx wrangler deploy`. Does nothing on your own machine.
set -e
[ -n "$WORKERS_CI" ] || exit 0
echo "TIA: building the archive with $(python3 --version)"
python3 -m pip install --quiet --disable-pip-version-check pillow
python3 tools/build_archive.py
test -f archive/_build.js && test -f archive/index.html
