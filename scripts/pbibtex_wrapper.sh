#!/bin/sh
# Wrapper to call pbibtex only when the aux file contains bibliography data.
# Improves robustness for different aux encodings and adds diagnostic output.
# Usage: sh scripts/pbibtex_wrapper.sh BASENAME

BN="$1"
if [ -z "$BN" ]; then
  echo "Usage: $0 BASENAME" >&2
  exit 1
fi

AUXFILE="${BN}.aux"
BLOGFILE="${BN}.blg"

if [ ! -f "$AUXFILE" ]; then
  echo "No aux file: $AUXFILE — skipping pbibtex." >&2
  : > "$BLOGFILE"
  exit 0
fi

# Use a simpler regexp (extended) to avoid backslash/escaping pitfalls.
# Match any occurrence of bibdata, bibstyle or citation (case-sensitive as in .aux).
if grep -E -q 'bibdata|bibstyle|citation' "$AUXFILE"; then
  echo "Aux file $AUXFILE: bibliography commands found — running pbibtex on $BN" >&2
  echo "--- First matching lines:" >&2
  grep -E 'bibdata|bibstyle|citation' "$AUXFILE" | sed -n '1,5p' >&2 || true
  pbibtex -kanji=utf8 "$BN"
  exit $?
else
  echo "Aux file $AUXFILE contains no bibliography commands — skipping pbibtex." >&2
  # create an empty blg so latexmk doesn't error looking for it
  : > "$BLOGFILE"
  exit 0
fi
