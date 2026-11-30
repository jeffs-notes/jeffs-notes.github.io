# Chapter sheets

Each chapter sheet is one plain-text file in this folder:

    _chapters-source/<book>/<chapter>.md      for example  _chapters-source/helaman/5.md

The script `build.py` reads those files and writes the web pages:

    chapters/<book>/<chapter>.html            for example  chapters/helaman/5.html
    chapters/index.html                       the page that links to every sheet

## To add or change a chapter

1. Add or edit the sheet in this folder. Book folder names are: 1-nephi, 2-nephi, jacob, enos, jarom, omni, words-of-mormon, mosiah, alma, helaman, 3-nephi, 4-nephi, mormon, ether, moroni.
2. Run `python3 _chapters-source/build.py`.
3. Commit both the sheet and the rebuilt files in `chapters/`.

Do not edit the files in `chapters/<book>/` or `chapters/index.html` by hand. They are rewritten every time the script runs. The look of the pages is in `chapters/chapters.css`.

## What a sheet looks like

The first line is `# Book Chapter — Title`. The next paragraph, in bold, is the one-sentence summary. After it comes one line of three to five short phrases (three to five words each) naming what happens, separated by semicolons: `Key points: Nephi asks for famine; People repent, rain returns; ...`. These show on the index page. Then these sections, each starting with `## `:

Setting, Who wrote this, People, Where this fits, Doctrine taught, Verses often quoted, Verse by verse, Takeaways.

In "Verses often quoted," each line is `- **Helaman 5:12:** "exact words from the verse" Why it is cited.`
In "Verse by verse," each line is `- **vv. 1–4:** What happens.`

This folder starts with an underscore so GitHub Pages does not publish it.
