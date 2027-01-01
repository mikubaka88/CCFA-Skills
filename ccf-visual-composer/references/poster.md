# Academic poster production

For an actual print or digital poster, integrate supplied figures and typeset copy. A title, abstract or script alone belongs to the writer. A “poster paper” can be a publication type. Do not create a poster unless a poster is requested.

## Decide what a passerby should notice

Use the paper, checked results, existing figures and the intended audience. Choose the question or finding the reader should remember from a few steps away. Pick its strongest figure first. Give the author and affiliation line, comparison conditions and explanatory captions space near the material they identify. Preserve necessary method detail, attribution and anonymity. Use supplied logos, links and QR destinations only. Test a QR in the final export if present. For a proposal or incomplete study use the question and supported mechanism instead of inventing a result. A paper PDF is convenient, not required.

Verify official event and track dimensions when relevant, including maximum size versus required canvas, orientation, margins and format. Explicit dimensions override a draft default. If unspecified and no event rule applies, choose a working size appropriate to the figures and identify it as a design choice. A0 is 841 × 1189 mm. A landscape A0 swaps those sides.

## Compose around the evidence

- A wide mechanism, timeline or comparison can carry the page across two columns with a narrow explanation beside it. For a portrait page put the question and key visual above the fold, followed by compact reading columns. For a dense comparison align analytical rows to the same baseline. Fit the aspect ratios before writing into fixed boxes.
- Use one typographic identity with a large finding, quiet metadata and short, specific subheads. Let one strong field, a data-derived motif, or a large image anchor the layout. Reuse the figure's semantic colors. Avoid a wall of equal rounded cards, decorative icons, gradients on every block or a miniaturized paper. Compose at the intended viewing distance.
- Use the existing manuscript assets where legible. Redraw numerical figures at the required size from their measurements when necessary. A new conceptual diagram follows the existing GPT Image route separately. Keep that final raster intact. Text, rules and the poster itself are ordinary page layout.
- Compare alternative thumbnail compositions when the figure shape or density leaves a real choice. Reuse the same content. Keep the strongest legible one, without running extra image generations or waiting for a style vote unless requested. Revise only affected regions.

## Editable source and checked PDF

Use the current native source when one exists. For new work, start from the [editable example](../resources/presentation/poster.html) or the required venue layout. The [numerical example](../resources/presentation/motion_study.py) builds the sample assets locally. Replace all example copy and images with the current material. The template supports wide and tall aspect ratios. No sample image or number belongs in a real poster.

To rebuild the [synthetic example](../resources/presentation/motion_study.py) in a dedicated work folder, use Python with NumPy, Matplotlib and Pillow 10.4 or newer. Append `--movie` to also render the study with FFmpeg. Use `--replace-example` only to refresh this same example. The output folder contains the generated HTML, figures, measurement grid and LaTeX fragment.

```bash
python <visual>/resources/presentation/motion_study.py --out-dir study --movie
```

From the generated folder, print `poster.html` using the command below with an absolute path to the helper. Swap the two millimetre values for the portrait variant. Check both at print resolution. The sample uses a size container to base its layout on the printed page.

For a local HTML page use one `main.poster`, mark non-overlapping editorial regions with `data-block` and short essential text such as the headline, attribution or measured takeaway with `data-required`. Use local PNG/JPEG/WebP artwork, CSS and fonts under the source folder. Keep other existing project assets at their original paths when the native renderer supports them. A review copy can reference a purposeful local export. No external scripts, remote fonts or file links are needed.

```bash
node <visual>/resources/presentation/print_poster.cjs poster.html --width 1189 --height 841 --pdf poster.pdf --preview proof.png --min-pt 22 --min-dpi 100
```

Node with Playwright and Chromium plus Python with PyMuPDF are optional for this route. Use `--browser` or `--python` for a particular installed executable. The example thresholds are for this proof. Use the actual venue, paper stock and viewing requirements. If this stack is absent, use another available local typesetter and equivalent checks. Do not replace a requested PDF with a prompt, thumbnail or HTML alone.

Check the **printed page**. The helper measures declared regions, overflow, required text, nominal font sizes, image fit and effective resolution. It reopens the PDF, checks page count, dimensions within browser rounding and required text, then exports the proof. It cannot judge every overlap or scientific assertion. Inspect the full-page thumbnail, dense crops, CJK glyphs, formulas, line endings, image detail, contrast and provenance. Shorten copy or move a block when it fails. Rebuild from the same source and recheck. Preserve the last usable output. Deliver the editable source with its assets and requested formats in the established presentation folder.
