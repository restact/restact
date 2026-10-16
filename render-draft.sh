#!/usr/bin/env bash
# Render an Internet-Draft: kramdown-rfc -> xml2rfc -> .txt + .html.
#
#   ./render-draft.sh [path/to/draft.md]
#
# Needs kramdown-rfc (Ruby gem) on PATH, and xml2rfc on PATH or in the Python
# venv named by RESTACT_RFC_VENV. kramdown-rfc fetches cited references from
# bib.ietf.org into a gitignored .refcache/ next to the draft.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DRAFT="${1:-$ROOT/draft-byrd-restact-protocol-00.md}"

if ! command -v kramdown-rfc >/dev/null 2>&1; then
  echo "error: kramdown-rfc not found on PATH (gem install kramdown-rfc)" >&2
  exit 1
fi

if [ -n "${RESTACT_RFC_VENV:-}" ]; then
  if [ ! -x "$RESTACT_RFC_VENV/bin/xml2rfc" ]; then
    echo "error: RESTACT_RFC_VENV is set but $RESTACT_RFC_VENV/bin/xml2rfc is missing" >&2
    exit 1
  fi
  XML2RFC="$RESTACT_RFC_VENV/bin/xml2rfc"
elif command -v xml2rfc >/dev/null 2>&1; then
  XML2RFC="$(command -v xml2rfc)"
else
  echo "error: xml2rfc not found on PATH or in \$RESTACT_RFC_VENV (pip install xml2rfc)" >&2
  exit 1
fi

# Run in the draft's directory so kramdown-rfc's .refcache/ lands next to it.
draftdir="$(cd "$(dirname "$DRAFT")" && pwd)"
stem="$(basename "${DRAFT%.md}")"
cd "$draftdir"
kramdown-rfc "$(basename "$DRAFT")" > "$stem.xml"
"$XML2RFC" --text --html "$stem.xml"
echo "Rendered: $draftdir/$stem.txt  $draftdir/$stem.html"
