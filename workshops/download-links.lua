-- Adds download links at the top of each workshop page: the Jupyter notebook and the
-- Quarto source. HTML pages only; the notebook itself gets nothing.
-- Used by workshops/_metadata.yml. The files are named after the page: 00-setup.qmd -> 00-setup.ipynb.
-- A page turns the links off with `download-links: false` (a stub with no notebook yet).
function Pandoc(doc)
  if not quarto.doc.is_format("html") or doc.meta["download-links"] == false then
    return doc
  end
  local stem = pandoc.path.split_extension(pandoc.path.filename(quarto.doc.input_file))
  -- One list item per file. The logo is decorative (alt=""): the link text names the file,
  -- so screen readers hear only that. The leading "/" lets Quarto fix the path per page.
  -- Each logo has its own height (the Jupyter file includes its wordmark, so it needs more room),
  -- but the same 1.3em width, so the two link texts line up. vertical-align centres the logo
  -- on the text: 0.3em minus half the height.
  -- data-noresolveinput stops Quarto from turning a link to a .qmd into a link to its .html page.
  local function item(file, logo, height, text)
    local style = string.format(
      "height: %.2fem; width: 1.3em; object-fit: contain; vertical-align: %.3fem; margin-right: 0.3em;",
      height, 0.3 - height / 2)
    return { pandoc.Plain({
      pandoc.RawInline("html", '<img src="/assets/' .. logo .. '" alt="" style="' .. style .. '">'),
      pandoc.Link(text, file, "", { download = file, ["data-noresolveinput"] = "true" }),
    }) }
  end
  local links = pandoc.BulletList({
    item(stem .. ".ipynb", "jupyter.svg", 1.3, "Download notebook (.ipynb)"),
    item(stem .. ".qmd", "quarto.svg", 0.95, "Download Quarto source (.qmd)"),
  })
  table.insert(doc.blocks, 1, pandoc.Div({ links }, pandoc.Attr("", { "download-links" })))
  return doc
end
