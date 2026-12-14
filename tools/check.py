# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow>=11,<13"]
# ///
"""Check the pack and regenerate the public catalogue from local files."""

import argparse
import csv
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def link(url):
    parts = urlsplit(url)
    require(
        parts.scheme == "https" and parts.hostname and not re.search(r"[\s<>]", url),
        url,
    )
    return f"<{url}>"


def licence(row):
    label = row["licence"]
    url = row["licence_url"]
    if label == "Public domain":
        link(url)
        return
    if label == "CC0 1.0":
        expected = "publicdomain/zero/1.0"
    else:
        match = re.fullmatch(
            r"CC (BY(?:-NC)?(?:-SA)?) (1\.0|2\.0|2\.5|3\.0|4\.0)", label
        )
        require(match, f"Unsupported licence {label}")
        expected = f"licenses/{match[1].lower()}/{match[2]}"
    require(
        url.rstrip("/") == "https://creativecommons.org/" + expected, f"{label} / {url}"
    )


def catalogue():
    manifest = read("manifest.json")
    geometry = read("geometry.json")
    names = read("names.json")
    style = read("artwork.json")
    require(
        style["schema_version"] == 1
        and style["display_name"] == "Photo"
        and style["rendering"]["paper_halo"] is False
        and style["terms"] == "LICENSE.md"
        and style["attribution"] == "ATTRIBUTION.md",
        "Check artwork.json",
    )
    birds = {p.relative_to(ROOT).as_posix() for p in (ROOT / "birds").glob("*.webp")}
    perch = "perches/banksia-branch.webp"
    require(
        set(manifest) == birds | {perch} and (ROOT / perch).is_file(),
        "Manifest and files disagree",
    )
    require(set(geometry) == birds, "Geometry and files disagree")
    rows = []
    found = {}
    for path in sorted(birds):
        stem = re.sub(r"-\d+$", "", Path(path).stem)
        r = manifest[path]
        pose = r["pose"]
        require(pose in {"branch", "flight", "ground", "water"}, path)
        require(
            r["medium"] == "photo" and r["direction"] in {"left", "right", "forward"},
            path,
        )
        found.setdefault(stem, set()).add(pose)
        with Image.open(ROOT / path) as im:
            require(im.format == "WEBP" and im.mode == "RGBA", path)
            alpha = im.getchannel("A")
            require(
                list(alpha.crop(alpha.getbbox()).size) == geometry[path]["cut"], path
            )
        x, y, right, bottom = geometry[path]["box"]
        require(0 <= x < right <= 1 and 0 <= y < bottom <= 1, path)
        licence(r)
        author = r["source"]
        require(author.strip() and not re.search(r"[|`\n]", author), path)
        source = link(r["url"])
        creator = link(r["profile"]) if "profile" in r else source
        credit = f"[`{author}`]({creator})"
        if "notice" in r:
            credit += " " + r["notice"]
        rows.append(
            f"| [{names[stem]}]({path}) | {pose} | {credit} | [Full photo]({source}) | "
            f"[{r['licence']}]({link(r['licence_url'])}) |"
        )
    require(set(found) == set(names), "Check names.json against the bird filenames")
    header = f"""# Photographers and sources

Thank you to the photographers who shared these birds. Open a bird for its cut-out or **Full photo** for the original photograph and its attribution. The photographer link goes to the credited source when a separate profile has not been verified.

We mask backgrounds, soften edges, crop and resize the photographs. A display may mirror them. Each adaptation keeps the licence shown below. See the [collection terms](LICENSE.md).

The empty frame uses the public domain [banksia illustration]({manifest[perch]["url"]}) from *The Botanical Magazine*, via [Fugleramme Classic](https://github.com/arnegiacomo/fugleramme/blob/main/assets/artwork/classic/ATTRIBUTION.md).

| Bird | Pose | Photographer | Source | Licence |
| --- | --- | --- | --- | --- |
"""
    return found, header + "\n".join(sorted(rows)) + "\n", len(birds)


def coverage(path, found):
    digest = hashlib.sha256("\n".join(sorted(found)).encode()).hexdigest()
    with path.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    regions = ["Oceania", "Africa", "Asia", "Europe", "North America", "South America"]
    by_region = {row["continent"]: row for row in rows}
    require(
        len(rows) == len(regions) and set(by_region) == set(regions),
        "Expected six continents",
    )
    lines = [
        "| Continent | Detections covered | Species covered |",
        "| --- | ---: | ---: |",
    ]
    for region in regions:
        row = by_region[region]
        require(
            row["inventory"] == digest,
            "Refresh the 2025 comparison for this species list",
        )
        total, covered = int(row["total"]), int(row["covered"])
        species, matched = int(row["species"]), int(row["matched"])
        require(0 <= covered <= total and total > 0, region)
        require(0 <= matched <= min(species, len(found)) and species > 0, region)
        slug = region.lower().replace(" ", "-")
        lines.append(
            f"| [{region}](gallery/{slug}.md) | {covered / total:.1%} | {matched / species:.1%} |"
        )
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument(
        "--coverage", type=Path, help="Private BirdWeather aggregate CSV"
    )
    args = parser.parse_args()
    found, credits, count = catalogue()
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    start, end = "<!-- coverage -->", "<!-- /coverage -->"
    require(
        readme.count(start) == readme.count(end) == 1
        and readme.index(start) < readme.index(end),
        "Coverage markers",
    )
    table = readme.split(start)[1].split(end)[0].strip().split("\n\n", 1)[1]
    if args.coverage:
        table = coverage(args.coverage, found)
    summary = f"**{count} photographs of {len(found)} species**\n\n{table}"
    readme = (
        readme.split(start)[0]
        + start
        + "\n"
        + summary
        + "\n"
        + end
        + readme.split(end)[1]
    )
    for path, content in {
        "ATTRIBUTION.md": credits,
        "README.md": readme,
    }.items():
        target = ROOT / path
        if args.write:
            target.write_text(content, encoding="utf-8")
        else:
            require(
                target.read_text(encoding="utf-8") == content,
                f"Stale {path}. Run with --write",
            )
    print(f"Checked {count} photographs of {len(found)} species")


if __name__ == "__main__":
    main()
