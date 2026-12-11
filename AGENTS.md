# Scientific talks workflow

- Preserve the user's slide style, notation, scientific figures and reveal sequences. Work incrementally and show each substantive increment for review.
- Treat each deck as an independent entity, with its own identity, navigation and downloads. Reusing an earlier deck as a template does not make it an "original" or parent deck. Do not add links to source or other decks unless the user explicitly requests them. For new decks, keep required assets within that deck rather than depending on another deck's published directory.
- Every completed slide update must also produce a current offline-editable PowerPoint (.pptx). Keep slide text native and mathematical formulas as native Office equations. Preserve reveals as animations; retain original paper figure panels as embedded images.
- For Zurich, `scripts/build_zurich_story.py` rebuilds the HTML deck and automatically runs `scripts/export_zurich_pptx.py`. The current PowerPoint is `outputs/Zurich-DML3-PowerPoint.pptx`; timestamped exports preserve earlier versions.
- Run `python3 scripts/export_zurich_pptx.py` after edits made without the story builder, including changes to rendering or figures. Verify the changed slides in the export.
- `ZURICH_SKIP_PPTX=1` is only for intermediate/debug builds. A completed update requires a successful PowerPoint export. If conversion fails, report it and fix it; never describe an old export as current.
- Publish the slides and associated downloads online through the existing GitHub Pages repository only when the user asks. Creating a local PowerPoint does not authorize publication, pushing commits or uploading unpublished source papers.
