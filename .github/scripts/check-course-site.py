#!/usr/bin/env python3
"""Check that this site still looks like the course site (github.com/ropes-lab/emda).

Usage, from this repo's root, with an up-to-date clone of the course site (git pull first):
    python3 .github/scripts/check-course-site.py ../emda
CI runs the same command (.github/workflows/checks.yml, job `sync`).

What it checks:
  1. emda.scss is still an exact copy of the course site's styles.scss.
  2. The parts of _quarto.yml that set the look still match the course site's _quarto.yml:
     title, search, navbar, sidebar style and entries, footer, theme, and the html format options.
     The two sidebars list the same entries, so a workshop added to only one of them is reported.
  3. The Quarto version pinned in this repo's workflows is the one the live course site was built with.

Differences that are on purpose, and so are not reported:
  - the course site's styles.scss is called emda.scss here, and workshops.scss is added after it;
  - the course site's images/ folder is assets/ here;
  - in each sidebar, the other site's pages are links to it by URL: here policies.qmd is
    .../emda/policies.html, and there workshops/00-setup.qmd is .../emda-workshops/workshops/00-setup.html;
  - this sidebar may have entries after the course site's (its Workshops section, until the
    course site has one too): they are listed as a note, not reported;
  - this footer has one more line at the end (the source link);
  - website keys only the course site needs (description, site-url), and any key only this site has.

Prints each difference and how to fix it, and exits with 1 if there is any (the CI job turns red).
Needs only Python 3 and Quarto: `quarto inspect` reads both _quarto.yml files.
"""
import difflib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parents[2]  # this repo's root
COURSE_URL = "https://ropes-lab.github.io/emda"
problems = []


def problem(title, details, fix):
    problems.append((title, details, fix))


def same(title, theirs, ours, fix):
    if theirs != ours:
        problem(title, f"course site: {json.dumps(theirs, ensure_ascii=False)}\n"
                       f"this site:   {json.dumps(ours, ensure_ascii=False)}", fix)


def quarto_config(project):
    """A project's _quarto.yml as Quarto reads it. Inspects a copy, so no .quarto/ cache is left behind."""
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copy(project / "_quarto.yml", tmp)
        out = subprocess.run(["quarto", "inspect", tmp], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)["config"]


def map_paths(value, old, new):
    """Replace a string everywhere inside a parsed YAML value."""
    return json.loads(json.dumps(value).replace(old, new))


if len(sys.argv) != 2:
    sys.exit(__doc__)
course = pathlib.Path(sys.argv[1]).resolve()
commit = subprocess.run(["git", "-C", str(course), "rev-parse", "--short", "HEAD"],
                        capture_output=True, text=True).stdout.strip()
print(f"Comparing with the course site at {course}" + (f" (commit {commit})" if commit else ""))

# ---- 1. Stylesheet -------------------------------------------------------------------------
theirs_css = (course / "styles.scss").read_text()
ours_css = (HERE / "emda.scss").read_text()
if theirs_css != ours_css:
    diff = list(difflib.unified_diff(ours_css.splitlines(), theirs_css.splitlines(),
                                     "emda.scss (this site)", "styles.scss (course site)",
                                     lineterm="", n=1))
    shown = "\n".join(diff[:60]) + ("\n..." if len(diff) > 60 else "")
    problem("emda.scss is no longer a copy of the course site's styles.scss", shown,
            "copy it over (cp ../emda/styles.scss emda.scss), never edit it; put any change "
            "this site needs in workshops.scss. Then render and run the accessibility check.")

# ---- 2. _quarto.yml ------------------------------------------------------------------------
T, O = quarto_config(course), quarto_config(HERE)
tw, ow = T.get("website", {}), O.get("website", {})
url = tw.get("site-url", COURSE_URL).rstrip("/")
here_url = ow.get("site-url", "").rstrip("/")  # this site's address, from its _quarto.yml
fix_yml = "copy the course site's setting into _quarto.yml"

for key in ("title", "search", "navbar"):
    same(f"website: {key}", tw.get(key), ow.get(key), fix_yml)

ts, os_ = tw.get("sidebar", {}), ow.get("sidebar", {})
same("website: sidebar: style", ts.get("style"), os_.get("style"), fix_yml)


def as_course_link(item):
    """A course-site sidebar entry, written as this site writes it: the course site's own pages
    become links to the course site, and its links to this site become this site's pages."""
    item = {"href": item} if isinstance(item, str) else dict(item)
    href = item.get("href")
    if href and here_url and (href.rstrip("/") == here_url or href.startswith(here_url + "/")):
        page = href[len(here_url):].strip("/") or "index.html"
        item["href"] = re.sub(r"\.html$", ".qmd", page)
    elif href and not re.match(r"[a-z]+:", href):
        page = re.sub(r"\.(qmd|md|ipynb)$", ".html", href.lstrip("/"))
        item["href"] = f"{url}/" if page == "index.html" else f"{url}/{page}"
    if "contents" in item:
        item["contents"] = [as_course_link(i) for i in item["contents"]]
    return item


expected = [as_course_link(i) for i in ts.get("contents", [])]
ours_sidebar = os_.get("contents", [])
same("website: sidebar: the course site's entries (the first entries of this sidebar)",
     expected, ours_sidebar[:len(expected)],
     "make both sidebars list the same entries: same text, in the same order. The course site's "
     "pages are links to it here, and this site's Workshops section is copied there as links to "
     "this site (.qmd -> .html). A workshop added, renamed or removed here goes there too")
for extra in ours_sidebar[len(expected):]:
    name = extra if isinstance(extra, str) else extra.get("section") or extra.get("text") or extra.get("href")
    print(f"Note: the course site's sidebar has no entry for this site's '{name}' yet.")

tf, of = tw.get("page-footer", {}), ow.get("page-footer", {})
for side in ("left", "center", "right"):
    theirs = map_paths(tf.get(side), "/images/", "/assets/")
    ours = of.get(side)
    if isinstance(theirs, str) and isinstance(ours, str):
        match = ours.startswith(theirs)  # this footer may add lines after the course site's
    else:
        match = theirs == ours
    if not match:
        problem(f"website: page-footer: {side}",
                f"course site: {json.dumps(theirs, ensure_ascii=False)}\n"
                f"this site:   {json.dumps(ours, ensure_ascii=False)}",
                "start this footer with the course site's (images/ is assets/ here); "
                "copy any new image from the course site's images/ to assets/")

for key in sorted(tw.keys() - ow.keys() - {"description", "site-url"}):
    problem(f"website: {key} is set on the course site but not here",
            f"course site: {json.dumps(tw[key], ensure_ascii=False)}", fix_yml + ", if it affects the look")

th, oh = T.get("format", {}).get("html", {}), O.get("format", {}).get("html", {})
for key in th:
    if key != "theme":
        same(f"format: html: {key}", th[key], oh.get(key), fix_yml)
theme = map_paths(th.get("theme"), '"styles.scss"', '"emda.scss"')
if isinstance(theme, dict) and isinstance(theme.get("light"), list):
    theme["light"].append("workshops.scss")
elif isinstance(theme, list):
    theme.append("workshops.scss")
same("format: html: theme", theme, oh.get("theme"),
     "use the course site's theme, with styles.scss as emda.scss and workshops.scss last")

# ---- 3. Quarto version ---------------------------------------------------------------------
pinned = {}
for wf in sorted((HERE / ".github" / "workflows").glob("*.yml")):
    for v in re.findall(r"^\s*version:\s*([0-9][0-9.]*)", wf.read_text(), re.M):
        pinned.setdefault(v, set()).add(wf.name)
page = subprocess.run(["curl", "-sfL", "--max-time", "20", f"{url}/"], capture_output=True, text=True).stdout
live = re.search(r'name="generator" content="quarto-([0-9.]+)"', page)
if not live:
    print(f"Note: could not read the Quarto version of {url}/, so it was not compared.")
elif set(pinned) != {live.group(1)}:
    problem("Quarto version",
            f"course site: built with {live.group(1)} (live site)\n"
            f"this site:   pinned to " + "; ".join(f"{v} in {', '.join(sorted(f))}" for v, f in sorted(pinned.items())),
            f"pin {live.group(1)} in every workflow here, install the same version locally, "
            "render, and run the accessibility check")

# ---- Report --------------------------------------------------------------------------------
if not problems:
    print("In step with the course site.")
    sys.exit(0)

report = [f"{len(problems)} difference(s) from the course site:"]
for n, (title, details, fix) in enumerate(problems, 1):
    report += ["", f"{n}. {title}", *("   " + line for line in details.splitlines()), f"   Fix: {fix}"]
print("\n".join(report))
summary = os.environ.get("GITHUB_STEP_SUMMARY")
if summary:
    with open(summary, "a") as f:
        f.write("## Differences from the course site\n\n```\n" + "\n".join(report) + "\n```\n")
sys.exit(1)
