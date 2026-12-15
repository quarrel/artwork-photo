# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright", "pillow>=11,<13"]
# ///
"""Render the offline galleries and GitHub contact sheets."""

import argparse
import json
import re
from collections import defaultdict
from html import escape
from io import BytesIO
from pathlib import Path

from check import ROOT, read, require
from PIL import Image
from playwright.sync_api import sync_playwright

REGIONS = ("Oceania", "Europe", "North America", "Asia", "Africa", "South America")


def slug(name):
    return name.lower().replace(" ", "-")


def card(path, name, key, rank, variant, record):
    title = escape(name)
    pose = escape(record["pose"])
    notice = escape(record.get("notice", ""))
    author = escape(record["source"])
    source = escape(record["url"])
    licence = escape(record["licence"])
    terms = escape(record["licence_url"])
    scientific = escape(key.replace("-", " ").capitalize())
    src = escape("../" + path)
    return f"""<article data-variant="{variant}" hidden>
<a class="art" href="{src}" target="_blank" title="Full size · {title} · {pose}"><img loading="lazy" src="{src}" alt="{title}, {pose}"></a>
<div class="caption"><div class="kicker">№ {rank:02}　·　{pose}</div>
<h2>{title}</h2><i>{scientific}</i>
<div class="credit"><a href="{source}" title="{notice}" target="_blank">{author}</a>　·　<a href="{terms}" target="_blank">{licence}</a></div></div>
</article>"""


def render(directory, page, region, keys, photos, names, manifest):
    nav = []
    links = []
    for other in REGIONS:
        current = ' aria-current="page"' if other == region else ""
        nav.append(f'<a href="{slug(other)}.html"{current}>{other}</a>')
        links.append(
            f"[{other}]({slug(other)}.md)" if other != region else f"**{other}**"
        )
    cards = []
    titles = []
    for rank, key in enumerate(keys, 1):
        if key not in names:
            continue
        titles.append(names[key])
        # Mix poses on the first pass without changing species order.
        preferred = ("flight", "ground", "water", "branch")[(rank - 1) % 4]
        paths = sorted(
            photos[key], key=lambda p: (manifest[p]["pose"] != preferred, len(p), p)
        )
        for i, path in enumerate(paths):
            cards.append(card(path, names[key], key, rank, i, manifest[path]))

    stem = slug(region)
    template = Path(__file__).with_suffix(".html").read_text(encoding="utf-8")
    html = (
        template.replace("@REGION", region)
        .replace("@NAV", "".join(nav))
        .replace("@COUNT", str(len(titles)))
        .replace("@PHOTOS", str(len(cards)))
        .replace("@ART", "\n".join(cards))
    )
    target = directory / (stem + ".html")
    target.write_text(html, encoding="utf-8")
    page.goto(target.as_uri())
    page.add_style_tag(content="main { padding: 32px; }")
    lines = [
        f"# {region}",
        " · ".join(links),
        (
            f"**{len(titles)} of the estimated top 100 species** · {len(cards)} photographs. "
            "Only birds in the pack are shown. [How we select them](../COVERAGE.md#gallery)."
        ),
        "Open `gallery/"
        + stem
        + ".html` in a local copy of the pack to browse all poses and open individual photographs.",
        "[Photographers, originals and licences](../ATTRIBUTION.md) · Backgrounds masked and images resized. [Non-commercial collection](../LICENSE.md).",
    ]
    sheets = set()
    for start in range(0, len(titles), 10):
        if start:
            page.locator("#next").click()
        page.locator("main").evaluate(
            "m => Promise.all([...m.querySelectorAll('article:not([hidden]) img')].map(i => i.decode()))"
        )
        group = titles[start : start + 10]
        require(page.locator("article:visible h2").all_text_contents() == group, region)
        shot = page.locator("main").screenshot()
        sheet = directory / f"{stem}-{start // 10 + 1:02}.webp"
        with Image.open(BytesIO(shot)) as image:
            image.save(sheet, quality=85, method=5)
        sheets.add(sheet)
        lines.append(f"![{', '.join(group)}]({sheet.name})")
    (directory / (stem + ".md")).write_text("\n\n".join(lines) + "\n", encoding="utf-8")
    for old in directory.glob(stem + "-[0-9][0-9].webp"):
        if old not in sheets:
            old.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rankings", type=Path)
    args = parser.parse_args()
    build(ROOT, args.rankings)


def build(root, rankings_path):
    directory = root / "gallery"
    rankings = json.loads(rankings_path.read_text(encoding="utf-8"))
    require(set(rankings) == set(REGIONS), "Expected six continents")
    names, manifest = read("names.json", root), read("manifest.json", root)
    photos = defaultdict(list)
    for path in read("geometry.json", root):
        photos[re.sub(r"-\d+$", "", Path(path).stem)].append(path)
    require(set(photos) == set(names), "Check species names")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            channel="chrome",
            args=["--password-store=basic", "--use-mock-keychain", "--disable-sync"],
        )
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        for region in REGIONS:
            keys = rankings[region]
            require(len(keys) == len(set(keys)) == 100, region)
            require(
                all(re.fullmatch(r"[a-z]+(?:-[a-z]+)+", key) for key in keys), region
            )
            require(set(keys).intersection(names), f"No gallery matches for {region}")
            render(directory, page, region, keys, photos, names, manifest)
        browser.close()


if __name__ == "__main__":
    main()
