# Scientific talks

## Life science seminar, Würzburg — 21 April 2026

“What can data science do for you?” — from bacterial single cells to growth predictions.

The presentation has 83 active slides and 141 reveal states, in the original
order, including the appendix. The 36 source slides marked skipped in Keynote
remain skipped.

The presentation is in `site/lifescience/`. Serve `site/` with any static web
server. It has no build step or external runtime dependencies.

Use the arrow keys or Space for the original click sequence, F for fullscreen,
and Escape for the slide list. Each reveal has a stable URL.

### Editing

`site/lifescience/deck.json` is the authoritative editable source. Slides have
stable IDs, texture objects (artwork plus native text), and an ordered array of
reveal states. Text is actual selectable SVG text, never a slide screenshot.
Each text run has its string, position, size, font, weight, color and baseline.
Each artwork asset has its own bounds. Original scientific lettering using
embedded figure fonts remains in the artwork. The state array specifies visibility
and position without changing the source text.

Global typography lives in the JSON's `typography` object. Set `fontFamily` to
override source fonts, `fontScale` to change sizes, and `preserveTextWidth` to
false to allow natural text width after reformatting. The initial conversion
retains source line widths to preserve the original composition.

Keep text changes in deck.json and shared rendering changes in slides.js or
slides.css. Do not repair output by adding masks or duplicate text.

### Provenance

The original Keynote is retained locally, unmodified, in `assets/` and is not
uploaded. Keynote's HTML export supplies original slide order, scene geometry,
and build events. Its PDF object resources supply text baselines and artwork.
Keynote's accessibility text and object bounds identify authored slide text.
Those text objects are disabled before rendering the artwork assets, so
the rendered artwork contains no duplicate of the reconstructed native text.
Lettering already embedded in original raster figures remains part of those
figures.

`scripts/ingest_keynote.py` documents the initial ingestion. It needs
pdfplumber, pypdfium2 and Pillow. It is not a routine build: rerunning it would
replace later edits to deck.json. Keep intentional edits in the source JSON.

GitHub Pages publishes the `site/` directory through the included workflow.

### PDF download

`site/downloads/Wuerzburg-LifeScience-2026-all-builds.pdf` includes all 141
reveal states, searchable vector text, clickable text references, and a
bookmark for each logical slide. It is approximately 20.6 MB.

`scripts/export_pdf.py` regenerates it from deck.json and the same artwork
assets, using ReportLab and Pillow. It currently uses the original Helvetica,
Arial and Menlo fonts installed with macOS. Opaque artwork uses high-quality
4:4:4 JPEG at its full web resolution; transparent artwork retains its alpha
channel. Font and placement edits in deck.json carry into the PDF.

Validation helpers check active-slide coverage, source paragraphs, every
reveal, backwards navigation and deep links. `render_review.cjs` uses Sharp
to render the same native SVG objects for visual review. `compare_source.py`
compares final states with Keynote's original rendered scenes. These helpers
use local exports in `work/` and are not needed to serve the presentation.

## Zurich development and PowerPoint delivery

`python3 scripts/build_zurich_story.py` updates the local HTML deck and exports
an editable PowerPoint automatically. `outputs/Zurich-DML3-PowerPoint.pptx` is
the current offline copy; timestamped exports retain previous versions.
Text remains editable, formulas become native Office equations, and reveals
become appear/disappear animations. Original paper figures remain images.

For figure or renderer changes made separately, run
`python3 scripts/export_zurich_pptx.py`. Use `--check` to verify dependencies.
Intermediate debugging may use `ZURICH_SKIP_PPTX=1`; completed changes require
a fresh successful export. The conversion uses the bundled Codex presentation
runtime, Chrome, and Pandoc. It does not publish anything.

Publish the browser version and a downloadable PDF to the existing GitHub Pages
site when explicitly requested. The editable PowerPoint and unpublished source
papers remain local.
