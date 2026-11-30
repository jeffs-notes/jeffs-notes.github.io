#!/usr/bin/env python3
"""Build the chapter sheet pages.

Reads every sheet in  _chapters-source/<book>/<chapter>.md
and writes            chapters/<book>/<chapter>.html
plus the index page   chapters/index.html

Run from anywhere:    python3 _chapters-source/build.py

To add a chapter: save its sheet as _chapters-source/<book>/<chapter>.md
(for example _chapters-source/3-nephi/11.md) and run this script again.
Do not edit the files in chapters/ by hand; they are rewritten on every run.
"""
import html
import re
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
OUT = ROOT / "chapters"

# (folder name, display name, number of chapters, code used in ChurchofJesusChrist.org links)
BOOKS = [
    ("1-nephi", "1 Nephi", 22, "1-ne"),
    ("2-nephi", "2 Nephi", 33, "2-ne"),
    ("jacob", "Jacob", 7, "jacob"),
    ("enos", "Enos", 1, "enos"),
    ("jarom", "Jarom", 1, "jarom"),
    ("omni", "Omni", 1, "omni"),
    ("words-of-mormon", "Words of Mormon", 1, "w-of-m"),
    ("mosiah", "Mosiah", 29, "mosiah"),
    ("alma", "Alma", 63, "alma"),
    ("helaman", "Helaman", 16, "hel"),
    ("3-nephi", "3 Nephi", 30, "3-ne"),
    ("4-nephi", "4 Nephi", 1, "4-ne"),
    ("mormon", "Mormon", 9, "morm"),
    ("ether", "Ether", 15, "ether"),
    ("moroni", "Moroni", 10, "moro"),
]
ALL = [(slug, name, n, code) for slug, name, count, code in BOOKS for n in range(1, count + 1)]

FONTS = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
    '<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@500;600;700&amp;'
    'family=Literata:ital,opsz,wght@0,7..72,400;0,7..72,600;1,7..72,400&amp;display=swap" rel="stylesheet">'
)
FOOTER = (
    "<footer>\n  <p>These notes are my own and are not an official publication of "
    "The Church of Jesus Christ of Latter-day Saints. "
    '<a href="{up}about.html">About these notes</a></p>\n</footer>'
)


def inline(text):
    """Escape text and apply bold, curly quotes and apostrophes."""
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r'"([^"]*)"', "“\\1”", text)
    return text.replace("'", "’")


def parse(path):
    """Turn one sheet into {title, subtitle, summary, sections:[(heading, blocks)]}."""
    lines = path.read_text(encoding="utf-8").splitlines()
    sheet = {"title": "", "subtitle": "", "summary": "", "points": [], "sections": []}
    blocks = None
    for raw in lines:
        line = raw.rstrip()
        if not line.strip():
            continue
        if line.startswith("# "):
            head = line[2:].strip()
            sheet["title"], _, sheet["subtitle"] = [p.strip() for p in head.partition("—")]
        elif line.startswith("## "):
            blocks = []
            sheet["sections"].append((line[3:].strip(), blocks))
        elif blocks is None and line.lower().startswith("key points:"):
            sheet["points"] = [p.strip() for p in line.split(":", 1)[1].split(";") if p.strip()]
        elif blocks is None:
            sheet["summary"] = line.strip().strip("*")
        elif line.startswith("- "):
            if not blocks or blocks[-1][0] != "ul":
                blocks.append(("ul", []))
            blocks[-1][1].append(line[2:].strip())
        elif re.match(r"\d+\. ", line):
            if not blocks or blocks[-1][0] != "ol":
                blocks.append(("ol", []))
            blocks[-1][1].append(re.sub(r"^\d+\. ", "", line).strip())
        else:
            blocks.append(("p", line.strip()))
    if not sheet["title"]:
        sys.exit(f"{path}: the first line must be '# Book Chapter — Title'")
    return sheet


def render_section(heading, blocks):
    out = [f'<section>\n<h2>{inline(heading)}</h2>']
    for kind, body in blocks:
        if kind == "p":
            out.append(f"<p>{inline(body)}</p>")
        elif kind == "ul" and heading == "Verse by verse":
            out.append('<dl class="verses">')
            for item in body:
                m = re.match(r"\*\*(.+?):\*\*\s*(.*)", item)
                label, text = (m.group(1), m.group(2)) if m else ("", item)
                out.append(f"  <div><dt>{inline(label)}</dt><dd>{inline(text)}</dd></div>")
            out.append("</dl>")
        elif kind == "ul" and heading == "Verses often quoted":
            out.append('<ul class="quoted">')
            for item in body:
                m = re.match(r'\*\*(.+?):\*\*\s*"([^"]+)"\s*(.*)', item)
                if m:
                    out.append(
                        f'  <li><span class="ref">{inline(m.group(1))}</span>'
                        f'<q>{inline(m.group(2))}</q>'
                        f'<span class="why">{inline(m.group(3))}</span></li>'
                    )
                else:
                    out.append(f"  <li>{inline(item)}</li>")
            out.append("</ul>")
        else:
            cls = ' class="takeaways"' if heading == "Takeaways" else ""
            out.append(f"<{kind}{cls}>")
            out.extend(f"  <li>{inline(item)}</li>" for item in body)
            out.append(f"</{kind}>")
    out.append("</section>")
    return "\n".join(out)


def chapter_page(key, sheet, have):
    slug, name, n, code = key
    i = ALL.index(key)
    pager = []
    for label, j in (("Previous", i - 1), ("Next", i + 1)):
        if 0 <= j < len(ALL) and ALL[j] in have:
            s, nm, num, _ = ALL[j]
            pager.append(
                f'<a class="{label.lower()}" href="../{s}/{num}.html">'
                f'<span>{label}</span>{nm} {num}</a>'
            )
        else:
            pager.append(f'<span class="{label.lower()} empty"></span>')
    church = f"https://www.churchofjesuschrist.org/study/scriptures/bofm/{code}/{n}?lang=eng"
    title = f"{name} {n}"
    body = "\n\n".join(render_section(h, b) for h, b in sheet["sections"])
    desc = html.escape(sheet["summary"], quote=True)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}: {html.escape(sheet['subtitle'])} | Jeff's Gospel Study Notes</title>
<meta name="description" content="{desc}">
<meta name="author" content="Jeff McMullin">
{FONTS}
<link rel="stylesheet" href="../chapters.css">
</head>
<body>
<div class="page">

<nav class="site" aria-label="Site">
  <a href="../../index.html">Jeff&rsquo;s Notes</a>
  <a href="../index.html">Chapter by Chapter</a>
  <a href="../../about.html">About</a>
</nav>

<header>
  <p class="kicker">{title}</p>
  <h1>{inline(sheet['subtitle'])}</h1>
  <p class="deck">{inline(sheet['summary'])}</p>
  <p class="actions">
    <a href="{church}">Read {title} on ChurchofJesusChrist.org</a>
    <button type="button" onclick="window.print()">Print this sheet</button>
  </p>
</header>

<main>
{body}
</main>

<nav class="pager" aria-label="Chapters">
  {pager[0]}
  <a class="all" href="../index.html">All chapters</a>
  {pager[1]}
</nav>

{FOOTER.format(up="../../")}

</div>
</body>
</html>
"""


def index_page(sheets):
    parts = []
    for slug, name, count, _ in BOOKS:
        done = [(n, sheets[k]) for k in sheets if k[0] == slug for n in [k[2]]]
        done.sort()
        cells = []
        for n in range(1, count + 1):
            if any(d[0] == n for d in done):
                cells.append(f'<li><a href="{slug}/{n}.html" aria-label="{name} {n}">{n}</a></li>')
            else:
                cells.append(f'<li><span aria-label="{name} {n}, not yet written">{n}</span></li>')
        count_note = f"{len(done)} of {count}" if done else "none yet"
        block = [
            f'<details class="book">\n<summary><h2>{name}</h2>'
            f'<span class="count">{count_note}</span></summary>',
            '<ol class="grid">', "  " + "".join(cells), "</ol>",
        ]
        if done:
            block.append('<details class="summaries">\n<summary>Chapter-by-chapter summaries</summary>')
            block.append('<ul class="titles">')
            for n, sheet in done:
                points = "".join(f"<span>{inline(p)}</span>" for p in sheet["points"])
                block.append(
                    f'  <li><a href="{slug}/{n}.html">{name} {n}</a>'
                    f'<span><strong>{inline(sheet["subtitle"])}</strong>'
                    f'<span class="points">{points}</span></span></li>'
                )
            block.append("</ul>\n</details>")
        block.append("</details>")
        parts.append("\n".join(block))
    body = "\n\n".join(parts)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Chapter by Chapter | Jeff's Gospel Study Notes</title>
<meta name="description" content="Takeaway sheets for chapters of the Book of Mormon: context, people, doctrine, a verse-by-verse outline, and insights.">
<meta name="author" content="Jeff McMullin">
{FONTS}
<link rel="stylesheet" href="chapters.css">
</head>
<body>
<div class="page">

<nav class="site" aria-label="Site">
  <a href="../index.html">Jeff&rsquo;s Notes</a>
  <a href="index.html" aria-current="page">Chapter by Chapter</a>
  <a href="../about.html">About</a>
</nav>

<header>
  <h1>Chapter by Chapter</h1>
  <p class="deck">A takeaway sheet for each chapter of the Book of Mormon: the setting, the people, who wrote it, the doctrine taught, a verse-by-verse outline, and a few insights.</p>
  <p class="meta">{len(sheets)} of {len(ALL)} chapters so far. Choose a book to see its chapters; those with a sheet are highlighted.</p>
</header>

<main>
{body}
</main>

{FOOTER.format(up="../")}

</div>
</body>
</html>
"""


def main():
    sheets = {}
    for key in ALL:
        path = SRC / key[0] / f"{key[2]}.md"
        if path.exists():
            sheets[key] = parse(path)
    known = {SRC / k[0] / f"{k[2]}.md" for k in ALL}
    for stray in sorted(SRC.glob("*/*.md")):
        if stray not in known:
            print(f"skipped (not a Book of Mormon chapter): {stray.relative_to(ROOT)}")
    for key, sheet in sheets.items():
        target = OUT / key[0] / f"{key[2]}.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(chapter_page(key, sheet, sheets), encoding="utf-8")
    OUT.mkdir(exist_ok=True)
    (OUT / "index.html").write_text(index_page(sheets), encoding="utf-8")
    print(f"built {len(sheets)} chapter pages and chapters/index.html")


if __name__ == "__main__":
    main()
