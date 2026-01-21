#!/usr/bin/env bash
set -euo pipefail

# Generate a PDF.js-friendly PDF by re-embedding fonts with Ghostscript.
# Usage: bash scripts/pdf_compat.sh [input_pdf] [output_pdf]

ROOT_DIR=$(cd "$(dirname "$0")/.." && pwd)
IN_PDF=${1:-"$ROOT_DIR/out/main.pdf"}
OUT_PDF=${2:-"$ROOT_DIR/out/main_compat.pdf"}

if [ ! -f "$IN_PDF" ]; then
  echo "[pdf_compat] Input PDF not found: $IN_PDF" >&2
  echo "[pdf_compat] Build your thesis first (latexmk) so that out/main.pdf is created." >&2
  exit 1
fi

# Try to locate Ghostscript. Prefer Homebrew paths if available.
is_gs_usable() {
  local bin="$1"
  # Quick sanity check: run a no-op. If init files are missing, this will fail.
  "$bin" -q -dNODISPLAY -c quit >/dev/null 2>&1
}

# Prefer known Homebrew Cellar or Apple Silicon paths before generic shims.
CANDIDATES=(
  "/opt/homebrew/bin/gs"
  "/usr/local/Cellar/ghostscript/10.05.1/bin/gs"
  "/usr/local/bin/gs"
  "gs"
)

GS_BIN=""
for c in "${CANDIDATES[@]}"; do
  if command -v "$c" >/dev/null 2>&1; then
    if is_gs_usable "$c"; then
      GS_BIN="$c"
      break
    fi
  fi
done

if [ -z "$GS_BIN" ]; then
  echo "[pdf_compat] Ghostscript not found. Please install it (e.g., brew install ghostscript)." >&2
  exit 1
fi

echo "[pdf_compat] Using Ghostscript: $GS_BIN ($($GS_BIN --version 2>/dev/null || echo unknown))"
echo "[pdf_compat] Input : $IN_PDF"
echo "[pdf_compat] Output: $OUT_PDF"

# Produce a compatibility PDF with embedded/subsetted fonts.
"$GS_BIN" \
  -dBATCH \
  -dNOPAUSE \
  -sDEVICE=pdfwrite \
  -dCompatibilityLevel=1.4 \
  -dEmbedAllFonts=true \
  -dSubsetFonts=true \
  -dCompressFonts=true \
  -dDetectDuplicateImages=true \
  -dPDFSETTINGS=/prepress \
  -sOutputFile="${OUT_PDF}" \
  "${IN_PDF}"

echo "[pdf_compat] Done. Wrote ${OUT_PDF}"