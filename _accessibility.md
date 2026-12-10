# Accessibility reference

Working reference for this site. The leading `_` keeps Quarto from publishing it.

- **Rules:** [Rutgers RADR Accessibility Best Practices for Digital Content](https://radr.rutgers.edu/resource/accessibility-best-practices-digital-content), plus its [math page](https://radr.rutgers.edu/resource/making-math-accessible).
- **Target level:** WCAG 2.1 AA. The RADR pages name no WCAG level; 2.1 AA is the level in the 2024 DOJ ADA Title II rule. Confirm with RADR.

## Checklist: Rutgers rule → Quarto practice

| Rutgers rule | In this site |
|---|---|
| Headings | YAML `title` is the only H1. The body starts at `##`. Never skip a level (`##` → `###` → `####`). |
| Lists | Real Markdown lists (`-` or `1.`), never lines made to look like a list. |
| Meaningful links | `[descriptive text](url)`. No bare URLs, no "click here", no icon-only links. |
| Alt text | `#| fig-alt:` on every figure, under 120 characters, never starting "image of". Give the takeaway in the body text too. Never leave it empty: `fig-alt: ""` gives the plot no alt attribute at all, which fails CI. Plots need `fig-format: svg` (problem #2). |
| Tables | Real tables with a header row and a caption. Name every header cell, top-left included. No merged cells, no screenshots of tables. |
| Color & contrast | Text contrast of at least 4.5:1. Color is never the only cue: also use line style, markers or labels. |
| Math | LaTeX in `$…$` and `$$…$$`, rendered by MathJax (the Quarto default). Never show equations as images. |
| Unicode in code | Symbols like `Δ` (typed `\Delta`+Tab) are fine as identifiers, but gloss each one in words the first time it appears and avoid the characters screen readers mishandle (`xᵢ`, `∑`). Keep notation itself in `$…$` math, not Unicode in prose. See [Unicode symbols in Julia code](#unicode-symbols-in-julia-code). |
| Diagrams | Mermaid ignores `fig-alt`. Put `accTitle:` and `accDescr:` inside the diagram source (problem #8). |
| Video | Captions, and say aloud what is on screen (slide titles, what you write or point at). |

## How to check

1. **While writing:** run `quarto preview --profile a11y`. An axe-core report (WCAG 2.1 AA) appears at the bottom of each page. The profile lives in `_quarto-a11y.yml` and is never published.
2. **On every push:** the GitHub Action runs pa11y-ci (axe-core, WCAG 2.1 AA) on every rendered page. See `.github/workflows/publish.yml`.
   - pa11y also fails on axe's "needs review" items, where axe can't decide. A human checks each one.
   - Items that were checked by hand and found to pass are excluded with `hideElements` in `.pa11yci.json` (problems #10–12). JSON has no comments, so the reasons live here.
   - CI uses a newer axe (4.13) than the in-page report from step 1 (Quarto's bundled 4.10.3), so CI can flag things the preview doesn't.
3. **Spot checks:** use the [WAVE extension](https://wave.webaim.org/extension/) to see the heading outline and alt text in place. Use the [WebAIM contrast checker](https://webaim.org/resources/contrastchecker/), or the TPGi and Deque checkers that RADR names, for colors.
4. **Before release:** do the VoiceOver pass below.

Automated tools did **not** flag these in our audit, so check them by hand:
- whether alt text is meaningful
- pages with several H1s
- tables with no caption
- unnamed Mermaid diagrams
- whether math reads sensibly
- links told apart only by color, when an underline exists but can't be seen (problem #14)

### VoiceOver pass (macOS, about 10 minutes per page)

`VO` = Control+Option. Toggle VoiceOver with Cmd+F5.

- **Rotor (`VO`+U):** the headings list should be one H1 (the title) and a sensible outline. Every link in the links list should make sense on its own.
- **Graphics (`VO`+Cmd+G):** each plot reads a meaningful description.
- **Tables (`VO`+Cmd+T):** the caption is announced, and header names are read with the cells.
- **Math:** move to an equation and listen. Interact with `VO`+Shift+Down to explore its parts.
- **Code:** step through a code block line by line.

## Unicode symbols in Julia code

Julia lets you type mathematical symbols as identifiers — `Δ` from `\Delta`+Tab, `σ` from `\sigma`, `∑` from `\sum` — which is appealing because the code can mirror the notation used in the surrounding text. The convenience comes with an accessibility cost inside code blocks, and it is a different cost from the one for display math.

Why it needs care:

- Display math in `$…$` is rendered by MathJax, which carries semantic markup that a screen reader can read and explore (see the Math row above and the open items below). A Unicode character sitting in a code block gets none of that. Screen readers announce these characters unevenly: Greek letters are often read by name, but operators such as `∑`, `∏`, and `⊗`, primes, and especially the subscript and superscript characters (`xᵢ`, `x²`) are frequently misread, read as a raw code point, or skipped altogether.
- Visually identical characters — a Latin `A`, a Greek `Α`, a Cyrillic `А` — are indistinguishable on screen but different to both the parser and the screen reader, so a reader cannot always tell which identifier is meant.
- Braille displays and some fonts may not represent a given glyph, leaving a missing-character box in its place.

Best practice for pages on this site:

- Keep mathematical notation in LaTeX math (`$\Delta x$`), not as Unicode characters dropped into prose. Prose and equations are where the accessible rendering lives.
- Unicode identifiers in code are allowed, and they can genuinely aid readability, but gloss each one in words the first time it appears — in the surrounding sentence or a comment, for example `# Δ (delta) is the change in load`. The meaning must never rest on the symbol alone.
- Show the input shortcut at least once (`\Delta`+Tab), so every reader can reproduce the character.
- Prefer the forms screen readers handle well: write `x_i` or `x[i]` rather than the subscript `xᵢ`, and use a named function such as `sum(...)` rather than `∑` as an identifier.
- Do not mix look-alike alphabets; keep each identifier within a single script.

## Problem → solution log

Only real problems that came up. Each entry says where it was found.

1. **Captions fail contrast.** The Quarto `cosmo` gray `#6d7a86` is 4.39:1 on white.
   - *Found:* old simulations site audit, 2026-12-08: 129 elements on 10 pages (figure captions, table captions, section numbers). Reproduced on this site's theme.
   - *Fix:* `workshops.scss` sets captions to Rutgers Mid Gray `#666666` (5.74:1). Verified with axe. (Was `styles.css` until 2026-12-09.)
2. **Plots without alt text.**
   - *Found:* old site, 68 images, none with alt text.
   - *Fix:* `#| fig-alt:` in every figure cell (it is in `workshops/_template.qmd`).
   - *Found again, 2026-12-09 (Quarto 1.11.9, CairoMakie):* with the default PNG output, the Julia engine emits the plot as a raw HTML `<img>`, and Quarto drops `fig-alt` with no warning. The image has no alt at all.
   - *Fix:* `fig-format: svg` in `_quarto.yml`. The plot becomes a normal image with `alt` set from `fig-alt`. Verified on a CairoMakie plot.
   - *Also:* `fig-alt: ""` leaves the `alt` attribute off entirely (axe `image-alt`, critical). Verified 2026-12-09.
   - *Notebooks:* the `.ipynb` output has no place for alt text, and Quarto drops plot outputs from it. The HTML page is the accessible version.
3. **Several H1s and skipped heading levels.**
   - *Found:* old site; body headings used `#`, and some went `#` → `###`.
   - *Fix:* body starts at `##` and never skips a level.
4. **Tables without captions.**
   - *Found:* old site, 27 of 28 tables.
   - *Fix:* put `: caption text` under a Markdown table, which makes a real `<caption>`. If you add a label (`{#tbl-…}`) for cross-references, Quarto puts the caption outside the table in a `<figcaption>` instead. Check with VoiceOver which reads better.
5. **Empty header cells.** Rutgers says never leave the top-left cell blank.
   - *Found:* old site, R tables with row names, and the image column of the home-page listing.
   - *Fix:* name every column. The listing shows no images.
6. **Links with no text.**
   - *Found:* old site; the icon-only GitHub menu in the sidebar and the author e-mail envelope icon.
   - *Fix:* use text links only. Don't use icon-only `tools:` or author `email:`.
7. **Wide output that the keyboard can't scroll.**
   - *Found:* old site; wide `pre` printouts and wide tables.
   - *Fix:* keep printed output narrow by printing fewer columns or summarizing.
8. **Mermaid diagram with no accessible name.**
   - *Found:* old site, 3 diagrams. Test: `%%| fig-alt` is ignored.
   - *Fix:* inside the Mermaid source, add
     ```
     accTitle: Short title
     accDescr: One or two sentences saying what the diagram shows.
     ```
     The SVG then gets `<title>` and `<desc>`. Verified.
9. **Dark code colors on a light page.** With `_brand.yml`, Quarto 1.10 also builds a dark theme. Its code-highlighting stylesheet stays active on the light page, so built-ins like `CSV` turn lime (1.37:1).
   - *Found:* branding prototype, 2026-12-08.
   - *Fix:* `brand: light: _brand.yml` in `_quarto.yml`, which stops the dark theme from being built. Verified with axe and a screenshot.
   - *Now (2026-12-09):* `_brand.yml` is gone. The theme is `theme: light: [...]` only, as on the course site, so no dark theme is built. Code colors rechecked with axe on `workshops/tools.html`: 0 problems.
   - *Recheck* when upgrading Quarto, or if a `_brand.yml` comes back.
10. **Search box announced as "Submit."** Quarto's search box puts `aria-label="Submit"` on a `<label>`. That label names the search field, so screen readers say "Submit, search field".
    - *Found:* first CI run, 2026-12-08, every page. axe `aria-prohibited-attr` (needs review).
    - *Fix:* `language: search-submit-button-title: "Search"` in `_quarto.yml`. Verified: the field's accessible name is now "Search".
    - *Excluded:* the `aria-label` on the `<label>` comes from Quarto's search library and is still there, but it does no harm now. pa11y ignores it via `.aa-Label`.
    - *Recheck* when upgrading Quarto. If the `aria-label` is gone, remove `.aa-Label` from `hideElements`.
11. **Sort menu contrast "could not be determined."**
    - *Found:* first CI run, home-page listing. axe `color-contrast` (needs review): the menu's dropdown arrow is a background image.
    - *Checked by hand:* text `#222222` on `#FFFFFF`, 15.9:1. Rechecked after the restyle (2026-12-09): `#5C5962` on white, 6.86:1. pa11y ignores it via `.quarto-listing-sort`.
    - *Alternative:* `sort-ui: false` in the listing removes the menu.
    - *Recheck* if the theme colors change.
12. **Math letters contrast "could not be determined."**
    - *Found:* first CI run, `workshops/tools.html`, `\text{TODO}`. MathJax 4 draws each letter in its own `mjx-c` element, too short for axe to judge.
    - *Checked by hand:* math text `#222222` on white, 15.9:1. Rechecked after the restyle (2026-12-09): `#5C5962` on white, 6.86:1. pa11y ignores it via `mjx-c`. Only the letter boxes are excluded; the rest of the math markup is still checked.
    - *Consequence:* CI can't see the contrast of colored math (`\color{…}`). Avoid it, or check each color by hand.
    - *Recheck* when upgrading Quarto or MathJax.

13. **Title-block labels fade below 4.5:1.** Quarto draws "Author" and "Published" at `opacity: .8`. Over the course site's lighter body gray, that fails contrast.
    - *Found:* restyle prototype, 2026-12-09. axe `color-contrast` (serious) on every workshop page.
    - *Fix:* `opacity: 1` in `workshops.scss`, which gives `#5C5962` on white at 6.86:1. Verified with axe.
    - *Recheck* if the body text color changes.
14. **Links told apart only by color.** The course site's link green and body gray are 1.1:1 apart.
    - *Found:* reading the course site's Jekyll stylesheet, 2026-12-09. Its underline was `#EEEBEE` (1.18:1 on white), nearly invisible; axe passed it because an underline technically existed.
    - *Found again:* the course site's Quarto version (2026-12-09) has no underline at all (`$link-decoration: none`). axe `link-in-text-block` (serious) on its home and policies pages.
    - *Fix:* `workshops.scss` underlines links in the page body in their own color. Verified with axe.
15. **Notebook download link disappears on narrow screens.** Quarto puts format links in the right margin, which is hidden below 992 px with no toggle. That includes people who zoom in (WCAG 1.4.10, Reflow).
    - *Found:* notebook-link prototype, 2026-12-09.
    - *Fix (first):* an empty `::: {.quarto-other-formats-target}` div near the top of every page.
    - *Fix (now, 2026-12-09):* `workshops/download-links.lua` adds the notebook and `.qmd` links as a list in the page body, with visible link text; the Jupyter and Quarto logos are decorative (`alt=""`). Quarto's margin link is off (`format-links: false`). No marker div is needed in the pages. Verified with axe and by accessible name at 1280 px and 500 px.

Problems #16–18 came from adopting the course site's Quarto stylesheet (`emda.scss`, an unmodified copy of its `styles.scss`), 2026-12-09. axe 4.13.0 with CI's settings found them on the course site itself, and on this site once the stylesheet was in. Each fix in `workshops.scss` is a small visible difference from the course site; they're also worth suggesting for the course site.

16. **Footer text fails contrast.** `#959396` on white at 12 px is 3.04:1.
    - *Fix:* body gray `#5C5962` (6.86:1). The footer's source link is green `#0F6E56` (6.2:1) and underlined. Verified with axe.
17. **Current sidebar page: contrast "could not be determined."** The highlight is a gradient, which axe can't measure (needs review, so CI fails).
    - *Fix:* a solid fill in the gradient's own color, `#EBEDF5`. Green on it: 5.3:1. Verified with axe.
18. **Section numbers fail contrast.** Quarto lightens the body gray for them, to `#9D9AA1` (about 2.8:1). axe reports them as "too short to determine" (needs review).
    - *Fix:* section numbers in body gray `#5C5962` (6.86:1). Verified with axe on headings and the table of contents.
19. **Callout titles fade below 4.5:1.** Quarto draws the callout header at `opacity: 85%` (75% for the simple style). That fades the body-gray title over the light header tint, the same kind of problem as #13.
    - *Found:* first use of callouts on the site, `workshops/00-setup.qmd`, 2026-12-09. axe `color-contrast` (serious) on both `callout-note` headers: `#74727A` on `#ECF4FC`, 4.26:1.
    - *Fix:* `opacity: 1` on the callout header in `workshops.scss`, which gives `#5C5962` on the note tint `#E9F2FC` at 6.07:1. The other callout tints are at least as light, so their titles pass by a wider margin. Verified with axe.
    - *Recheck* if the body text color changes.

## Open items

- **Math with MathJax 4** (the Quarto 1.10 default). Semantic markup (including Nemeth braille hints) and keyboard focus are present. The spoken text can only be checked in a real screen reader, so do the VoiceOver check. Fallback: MathJax 3, which gave the old site hidden screen-reader MathML.
- **Quarto's two unlabeled `<nav>` regions** (secondary nav and sidebar). axe best-practice `landmark-unique`; it comes from Quarto's template. Low priority.
- **Old page R1** (5.7 MB, self-contained) wasn't audited: headless Chrome never finished loading it.

## If you ever make a PDF

- **Typst:** `format: typst` with `pdf-standard: ua-1`.
  - *Caveat (2026-12-09):* PDF/UA-1 refuses to compile a page whose equations have no alt text. Tested on `workshops/00-setup.qmd`, which has inline math like `$3x + 2y$`: Typst stopped with `PDF/UA-1 error: missing alt text` on every equation, and no PDF was produced. A UA-conformant PDF therefore needs alt text on each equation (and image), not just `fig-alt` on plots. Where the HTML page is the accessible version and the PDF is only an alternate format, `format: typst` without `pdf-standard` renders a plain PDF that works.
- **LaTeX:** `format: pdf` with `pdf-standard: ua-2` and `documentclass: article`. KOMA classes, the default, don't tag correctly.
- **Validate:** install veraPDF with `quarto install verapdf` (Java is installed). Then check the PDF with VoiceOver; math is the weak point in PDFs.
