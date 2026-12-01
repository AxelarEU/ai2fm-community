#!/usr/bin/env python3
"""Give every published .fmscript a coloured companion page.

For each fmscript-standard/**/X.fmscript this writes X.md next to it: the script in an
```fmscript block (coloured by the site's colouriser) and a Download link to the raw file.
Jekyll turns X.md into X.html, and layout `standard` points the step page's example links
there. Re-run after copying a step folder in from the ai2fm-auto bundle:

    python3 _tools/fmscript_pages.py

It also gives every guides/<guide>/scripts/X.fmscript its coloured page X.md (layout `standard`, so the
script is coloured), with a Download link and a link back to the guides index. The guide's name comes
from GUIDE_TITLES; add a line there when a new guide folder is published.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "fmscript-standard"
GUIDES = Path(__file__).resolve().parent.parent / "guides"

# The guide folders published under guides/, and their titles on ai2fm.com.
GUIDE_TITLES = {
    "copy-your-first-script": "Copy your first script",
    "more-ways-in-and-out": "More ways to move your scripts",
    "validate-and-fix": "Validate and fix your code by AI",
}

def main() -> None:
    made = 0
    for script in sorted(ROOT.rglob("*.fmscript")):
        text = script.read_text(encoding="utf-8").replace("\r\n", "\n").rstrip("\n")
        fence = "````" if "```" in text else "```"
        back = ""
        for md in sorted(script.parent.glob("*.md")):
            if md.stem != script.stem and not (script.parent / f"{md.stem}.fmscript").exists():
                head = md.read_text(encoding="utf-8").split("\n---", 1)[0]
                title = next((l.split(":", 1)[1].strip().strip('"') for l in head.splitlines()
                              if l.startswith("title:")), md.stem)
                back = f"[← {title}]({md.stem}.html) · "
                break
        page = (
            "---\n"
            f"title: \"{script.stem}\"\n"
            "---\n\n"
            f"# {script.stem}\n\n"
            f"{back}<a href=\"{script.name}\" download>Download {script.name}</a>\n\n"
            f"{fence}fmscript\n{text}\n{fence}\n"
        )
        out = script.with_suffix(".md")
        if not out.exists() or out.read_text(encoding="utf-8") != page:
            out.write_text(page, encoding="utf-8")
            made += 1
    print(f"companion pages written: {made}")
    guide_pages()


def guide_pages() -> None:
    """guides/<guide>/scripts/X.fmscript -> X.md: the script coloured, a Download link, back to the guides."""
    made = 0
    for script in sorted(GUIDES.glob("*/scripts/*.fmscript")):
        guide = script.parent.parent.name
        if guide not in GUIDE_TITLES:
            raise SystemExit(f"guides/{guide}: add its title to GUIDE_TITLES")
        text = script.read_text(encoding="utf-8").replace("\r\n", "\n").rstrip("\n")
        fence = "````" if "```" in text else "```"
        title = f"{script.stem} — {GUIDE_TITLES[guide]}"
        page = (
            "---\n"
            "layout: standard\n"
            f"title: \"{title}\"\n"
            "---\n\n"
            f"# {script.stem}\n\n"
            f"From the guide **{GUIDE_TITLES[guide]}**.\n\n"
            f"[← ai2fm Guides](../../) · <a href=\"{script.name}\" download>Download {script.name}</a>\n\n"
            # raw: a calculation may contain {{ or {% , which Jekyll would otherwise read as Liquid.
            "{% raw %}\n"
            f"{fence}fmscript\n{text}\n{fence}\n"
            "{% endraw %}\n"
        )
        out = script.with_suffix(".md")
        if not out.exists() or out.read_text(encoding="utf-8") != page:
            out.write_text(page, encoding="utf-8")
            made += 1
    print(f"guide script pages written: {made}")


if __name__ == "__main__":
    main()
