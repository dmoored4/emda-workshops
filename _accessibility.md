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
| Alt text | `#| fig-alt:` on every figure, under 120 characters, never starting "image of". Give the takeaway in the body text too. Use `fig-alt=""` only for decorative images. |
| Tables | Real tables with a header row and a caption. Name every header cell, top-left included. No merged cells, no screenshots of tables. |
| Color & contrast | Text contrast of at least 4.5:1. Color is never the only cue: also use line style, markers or labels. |
| Math | LaTeX in `$…$` and `$$…$$`, rendered by MathJax (the Quarto default). Never show equations as images. |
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

### VoiceOver pass (macOS, about 10 minutes per page)

`VO` = Control+Option. Toggle VoiceOver with Cmd+F5.

- **Rotor (`VO`+U):** the headings list should be one H1 (the title) and a sensible outline. Every link in the links list should make sense on its own.
- **Graphics (`VO`+Cmd+G):** each plot reads a meaningful description.
- **Tables (`VO`+Cmd+T):** the caption is announced, and header names are read with the cells.
- **Math:** move to an equation and listen. Interact with `VO`+Shift+Down to explore its parts.
- **Code:** step through a code block line by line.

## Problem → solution log

Only real problems that came up. Each entry says where it was found.

1. **Captions fail contrast.** The Quarto `cosmo` gray `#6d7a86` is 4.39:1 on white.
   - *Found:* old simulations site audit, 2026-12-08: 129 elements on 10 pages (figure captions, table captions, section numbers). Reproduced on this site's theme.
   - *Fix:* `styles.css` sets captions to Rutgers Mid Gray `#666666` (5.74:1). Verified with axe.
2. **Plots without alt text.**
   - *Found:* old site, 68 images, none with alt text.
   - *Fix:* `#| fig-alt:` in every figure cell (it is in `workshops/_template.qmd`).
   - *To verify:* that the Julia engine passes it through to `<img alt>`.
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
   - *Recheck* when upgrading Quarto.
10. **Search box announced as "Submit."** Quarto's search box puts `aria-label="Submit"` on a `<label>`. That label names the search field, so screen readers say "Submit, search field".
    - *Found:* first CI run, 2026-12-08, every page. axe `aria-prohibited-attr` (needs review).
    - *Fix:* `language: search-submit-button-title: "Search"` in `_quarto.yml`. Verified: the field's accessible name is now "Search".
    - *Excluded:* the `aria-label` on the `<label>` comes from Quarto's search library and is still there, but it does no harm now. pa11y ignores it via `.aa-Label`.
    - *Recheck* when upgrading Quarto. If the `aria-label` is gone, remove `.aa-Label` from `hideElements`.
11. **Sort menu contrast "could not be determined."**
    - *Found:* first CI run, home-page listing. axe `color-contrast` (needs review): the menu's dropdown arrow is a background image.
    - *Checked by hand:* text `#222222` on `#FFFFFF`, 15.9:1. pa11y ignores it via `.quarto-listing-sort`.
    - *Alternative:* `sort-ui: false` in the listing removes the menu.
    - *Recheck* if the theme colors change.
12. **Math letters contrast "could not be determined."**
    - *Found:* first CI run, `workshops/tools.html`, `\text{TODO}`. MathJax 4 draws each letter in its own `mjx-c` element, too short for axe to judge.
    - *Checked by hand:* math text `#222222` on white, 15.9:1. pa11y ignores it via `mjx-c`. Only the letter boxes are excluded; the rest of the math markup is still checked.
    - *Consequence:* CI can't see the contrast of colored math (`\color{…}`). Avoid it, or check each color by hand.
    - *Recheck* when upgrading Quarto or MathJax.

## Open items

- **Math with MathJax 4** (the Quarto 1.10 default). Semantic markup (including Nemeth braille hints) and keyboard focus are present. The spoken text can only be checked in a real screen reader, so do the VoiceOver check. Fallback: MathJax 3, which gave the old site hidden screen-reader MathML.
- **Quarto's two unlabeled `<nav>` regions** (secondary nav and sidebar). axe best-practice `landmark-unique`; it comes from Quarto's template. Low priority.
- **Old page R1** (5.7 MB, self-contained) wasn't audited: headless Chrome never finished loading it.

## If you ever make a PDF

- **Typst:** `format: typst` with `pdf-standard: ua-1`.
- **LaTeX:** `format: pdf` with `pdf-standard: ua-2` and `documentclass: article`. KOMA classes, the default, don't tag correctly.
- **Validate:** install veraPDF with `quarto install verapdf` (Java is installed). Then check the PDF with VoiceOver; math is the weak point in PDFs.
