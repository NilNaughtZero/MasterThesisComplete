# AI Agent Instructions for This Thesis Repo

These instructions make AI agents productive in this LaTeX thesis project (macOS, pLaTeX + dvipdfmx).

## Repository Overview
- Root entry: `main.tex` orchestrates chapters (`chapter1.tex`–`chapter4.tex`), frontmatter (`cover.tex`, `acknowledgment.tex`, `achievements.tex`).
- Style/bibliography: `thesis3.sty`, `mybib.bib`, BibTeX styles (`junsurt.bst`, `ieicetr.bst`, `splncs03.bst`).
- Figures: under `figure/` by chapter (e.g., `figure/chapter_4/time/*.eps`). Prefer EPS assets for this toolchain.
- Build artifacts: compiled outputs in `out/` (e.g., `out/main.pdf`).

## Build Workflow (pLaTeX + dvipdfmx)
- Continuous build (already available as VS Code task):
  - `latexmk -pdfdvi -pvc -interaction=nonstopmode -synctex=1 -outdir=out main.tex`
- One-off build:
  - `latexmk -pdfdvi -interaction=nonstopmode -synctex=1 -outdir=out main.tex`
- Clean outputs:
  - `latexmk -C -outdir=out`
- Preview: LaTeXmk is configured to use Skim on macOS (auto-reload, SyncTeX).
- Bibliography: LaTeXmk calls `scripts/pbibtex_wrapper.sh` (UTF-8, runs only if `.aux` contains bibdata/citation).
- Index: `mendex` is set up via `latexmkrc` if index files exist.

## Post-processing & Compatibility
- Produce a PDF.js-friendly file by re-embedding fonts (Ghostscript):
  - `bash scripts/pdf_compat.sh out/main.pdf out/main_compat.pdf`
- `latexmkrc` prefers Homebrew Ghostscript in `PATH` and avoids forcing font env vars to prevent PDF.js rendering issues.

## Figures & Asset Conversion
- Source figures live under `figure/...` and are referenced as EPS in TeX (e.g., `\includegraphics{figure/chapter_4/time/arousal_arc_smoothed.eps}`).
- Convert PNG/JPG/PDF to EPS with the utility:
  - `python imgprocessor/any2eps.py` (defaults: in=`imgprocessor/in`, out=`imgprocessor/out`)
  - Options: `--recursive`, `--overwrite`, `--first-page`, `--last-page` (PDF→EPS via Ghostscript).
- Requirements: Ghostscript (`gs`) and Pillow (`pip install pillow`). Transparent PNGs are flattened to white.

## Conventions & Patterns
- Keep `!TEX root = main.tex` in chapters for editor tooling.
- Write and place new figures as `.eps` in appropriate `figure/chapter_X/...` folders to match existing layout.
- Citations: maintain `mybib.bib`; the pbibtex wrapper handles UTF-8 and creates empty `.blg` when skipping.
- Outputs go to `out/`; do not hardcode paths outside `out/` in TeX.
- Timezone is fixed to Asia/Tokyo in builds; avoid changing this unless necessary.

## VS Code Tasks
- Continuous build task: "latexmk watch (pLaTeX + dvipdfmx)" (background).
- Compatibility PDF task: "Generate compat PDF (Ghostscript)" runs `scripts/pdf_compat.sh` from workspace root.

## Integration Points
- Build tooling: LaTeXmk (`platex`, `dvipdfmx`, `mendex`), Ghostscript, pbibtex via wrapper.
- Image pipeline: Python (`imgprocessor/any2eps.py`) + Pillow + Ghostscript.

## Common Pitfalls
- EPS conversion requires Ghostscript; install via Homebrew if missing.
- If bibliography doesn’t run: wrapper skips when `.aux` lacks `bibdata`/`citation`; ensure proper `\bibliography{mybib}` and citations.
- Avoid overriding font env variables for dvipdfmx (see comments in `latexmkrc`).
