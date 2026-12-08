#!/bin/sh
# Runs on Cloudflare (Workers Builds) when it installs the project, before `npx wrangler deploy`:
# builds the archive pages from content/, since archive/ is not committed. Does nothing on your own machine.
set -e
[ -n "$WORKERS_CI" ] || exit 0
echo "TIA: building the archive with $(python3 --version)"
python3 -m pip install --quiet --disable-pip-version-check pillow
python3 tools/build_archive.py
test -f archive/_build.js && test -f archive/index.html
