# Project page template

The ForgePrint project page, stripped of ForgePrint. Astro + Tailwind + MDX,
originally [Roman Hauksson's academic project page template][tmpl], plus the
fixes and components that came out of actually shipping one.

[tmpl]: https://github.com/RomanHauksson/academic-project-astro-template

Built and verified: `npm run build` passes with 0 errors on a fresh copy.

## Start a new paper's page

```bash
cp -r E:/CodeUHM/project-page-template E:/CodeUHM/<Paper>_site
cd E:/CodeUHM/<Paper>_site/web
npm install
npm run dev          # http://localhost:4321
```

Then, in order:

1. `src/paper.mdx` — the whole page is this one file. Every `TODO` is a slot.
2. Figures: render the paper's PDFs into `src/assets/figures/` (see below).
3. `public/paper.pdf` — a copy of the arXiv build.
4. `public/thumbnail.png` — 1200x630, usually a crop of the teaser figure, then
   uncomment `thumbnail:` in the frontmatter. Without it a shared link has no
   preview image, which costs real clicks.
5. `bibliography.bib` — `python tools/build_bibliography.py ../../<paper>/bib`.

## Deploy

Create an empty GitHub repo named after the paper, push this directory to
`main`, then **Settings → Pages → Source: GitHub Actions**. That is all; the
URL is `https://<user>.github.io/<repo>/`.

`.github/workflows/astro.yml` carries two fixes over the upstream template:

- `BUILD_PATH: "web"`, so the repository root stays free for the code and
  evaluation suite the paper points readers at.
- The *Detect package manager* step probes `${{ env.BUILD_PATH }}`, not the
  repository root. Upstream it probes the root, so with the site in `web/` it
  finds no `package.json` and the deploy fails before it starts.

`--site` and `--base` come from `actions/configure-pages`, so nothing needs
configuring per repository and moving the site between repos changes no code.

## Figures: render them big

The figures in a paper are sized for a column a few inches wide. Rasterise at
the density the web needs, not the density LaTeX needed:

```bash
pdftoppm -png -r 300 -singlefile ../../<paper>/figures/pdf/fig_teaser.pdf \
         src/assets/figures/fig_teaser
```

Use a **higher** `-r` for figures the paper drew small. A 190x128pt half-column
figure at 220 dpi is only 582px wide; the page then stretches it across an
800px column and it looks soft on any retina screen. Those want 600-800 dpi.
Astro converts to AVIF with responsive sizes at build time, so oversampling
costs nothing at the far end.

`src/components/Picture.astro` takes `maxWidth` for figures that should not
fill the column:

```astro
<Picture src={figHeatmap} maxWidth="32rem" alt="..." />
```

## Tables: render the paper's own LaTeX, never retype

Retyped tables drift from the paper. `tools/` compiles the paper's real table
sources instead:

- `_preamble.tex` — copies the macros and colours a table needs (`\method`,
  `\ci`, row tints) and makes the float, caption and label no-ops, so the
  caption can be selectable HTML on the page instead of baked into an image.
  `\citeyearpar` maps to plain years, so no bibliography run is needed; add a
  key there when you add a baseline.
- `render_table.tex.example` — copy it per table, point it at the table source.

Run from the **paper root**, not from here:

```bash
pdflatex -include-directory=<site>/web/tools -output-directory=out \
         <site>/web/tools/render_table1.tex
pdfcrop --margins 6 out/render_table1.pdf out/t1.pdf
pdftoppm -png -r 300 -singlefile out/t1.pdf web/src/assets/tables/table1
```

Size the result so its glyphs match the body text. Measure rather than guess —
the main ForgePrint table first shipped rendering at 18.8px against 16px body
text, which read as a size too big before anyone could say why.

## References

The page has no inline citations if the figures carry them. `rehype-citation`
only emits entries it sees cited, so list those keys under `noCite:` in the
frontmatter or the reference list comes out empty.

`build_bibliography.py` drops `editor`, `publisher`, `address` and `month`.
Paper bibs mix full ACL Anthology entries carrying those with minimal ones that
do not; BibTeX styles paper over the difference, the APA CSL used here does
not, and the same venue renders two different ways.

## Numbering

Number figures and tables **as they appear on the page**, not as the paper
numbers them. A page that shows the paper's Figures 1-5 but only its Tables 2
and 4 should say Table 1 and Table 2. A reader who sees "Table 2" with no
Table 1 assumes something is missing.

## What is in here

| Path | |
|---|---|
| `web/src/paper.mdx` | The page. The only file with content in it. |
| `web/src/components/` | Generic. `TableOfContents`, `Collapsible`, `ScrollableFigure` and `CitedTable` were added for ForgePrint; the rest is upstream. |
| `web/recipes/` | Two paper-specific widgets kept as worked examples. See its README. |
| `web/tools/` | LaTeX table rendering, bibliography generation, citation-overlay measurement. |
| `web/src/assets/cover-*.jpg` | UNC Charlotte, for the header background. |

## Things that cost time the first round

- **Captions inherit `<Wide>`.** A caption inside a breakout figure runs the
  full width and, on a wide screen, slides under the fixed table of contents.
  Both figure components now pin captions to `--maximum-text-width`.
- **The table of contents sits over the header photo** until you scroll past
  it. It fades in; do not remove that.
- **Do not throttle scroll handlers with `requestAnimationFrame`** — it is
  paused in a background tab, and the active-section highlight silently stops.
- **`prose` vs `prose-lg`** in `src/pages/index.astro` is a ~10% change to the
  whole page's height. It is the cheapest length lever there is.
