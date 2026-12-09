<!--
  README skeleton: replace every TODO.
  Accessibility, the same rules as the site:
  - one H1, and no skipped heading levels
  - alt text on every image, saying what the badge measures
  - each status badge links to a page where its status can be read as text
    (screen readers read only the alt text, not "passing" or "failing" drawn in the badge)
-->

<div align="center">

# Energy Market and Data Analytics

<!-- TODO: confirm the official course title (also in _quarto.yml) -->

**TODO: one-sentence description of the site.**

[**Visit the course site**](https://dmoored4.github.io/energy-market-data-analytics/)

<!-- Status badges: each one links to where its status can be read -->
[![Publish job status](https://img.shields.io/github/check-runs/dmoored4/energy-market-data-analytics/main?nameFilter=publish&label=publish)](https://github.com/dmoored4/energy-market-data-analytics/actions/workflows/publish.yml)
[![Accessibility check status](https://img.shields.io/github/check-runs/dmoored4/energy-market-data-analytics/main?nameFilter=accessibility&label=accessibility)](https://github.com/dmoored4/energy-market-data-analytics/actions/workflows/publish.yml)
<!-- [![License](https://img.shields.io/github/license/dmoored4/energy-market-data-analytics)](LICENSE) -->

<!-- Fixed badges: the alt text says everything the badge says -->
[![Accessibility target: WCAG 2.1 AA](https://img.shields.io/badge/accessibility%20target-WCAG%202.1%20AA-222222)](_accessibility.md)

</div>

## About

<!-- TODO: course, term, department; who teaches the theory, who maintains the workshops -->

## For students

> [!TIP]
> TODO: where students should start (the site, not this repository).

## Accessibility

<!-- TODO: target standard, how pages are checked, limits of automated checks -->

> [!NOTE]
> TODO: how to report an accessibility barrier.

Problems found and how they were fixed: [`_accessibility.md`](_accessibility.md).

## For maintainers

### How publishing works

```mermaid
flowchart LR
  accTitle: How the site is published
  accDescr: Pages are rendered locally with Julia and the frozen results are committed. A push to main starts two GitHub Action jobs, one publishes the site to the gh-pages branch, the other checks every page with pa11y-ci.
  A[Edit a .qmd page] --> B[Render locally<br/>Julia runs the code] --> C[Commit _freeze/] --> D[Push to main]
  D --> E[publish job] --> F[gh-pages branch] --> G[Live site]
  D --> H[accessibility job<br/>pa11y-ci]
```

<!-- TODO: anything the diagram does not make clear -->

### Repository layout

<details>
<summary>Show the layout</summary>

<!-- TODO: folder and file tree, one line each -->

</details>

### Build locally

<!-- TODO: Julia environment setup, preview, render -->

### Add a workshop

<!-- TODO: steps for adding a page -->

## License

<!-- TODO: license for content and code; the Rutgers logo is a trademark and excluded -->

## Acknowledgments

<!-- TODO -->
