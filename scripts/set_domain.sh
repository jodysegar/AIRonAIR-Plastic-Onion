#!/usr/bin/env bash
# Usage: scripts/set_domain.sh aironair.org
# Points every absolute site URL at the new domain and writes the CNAME file GitHub Pages uses.
set -euo pipefail
D="$1"; cd "$(dirname "$0")/.."
OLD=$(grep -o 'https://[^ ]*sitemap.xml' robots.txt | sed 's#sitemap.xml##')
for f in scripts/build.py press.html contact.html robots.txt sitemap.xml; do sed -i "s#$OLD#https://$D/#g" "$f"; done
echo "$D" > CNAME
python3 scripts/build.py
echo "Now using https://$D/ (was $OLD)"
