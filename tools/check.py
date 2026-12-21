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


def read(name, root=ROOT):
    return json.loads((root / name).read_text(encoding="utf-8"))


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


def size_key(path, geometry):
    return hashlib.sha256(
        path.read_bytes() + json.dumps(geometry, sort_keys=True).encode()
    ).hexdigest()


def check_size(path, geometry, legacy, record):
    w, h = geometry["cut"]
    x, y, right, bottom = geometry["box"]
    span = max((right - x) * w, (bottom - y) * h)
    if (span < 600 or max(w, h) > 1200) and legacy != size_key(path, geometry):
        require(max(w, h) <= 1200, f"{path.name}: export at most 1200 px")
        require(
            record.get("quality_note", "").strip(),
            f"{path.name}: {span:.0f} px bird box below 600 px. Review in Spotlight and document any exception.",
        )
    return span, min(648 / span, 756 / max(w, h))


def check_photo(root, path, record):
    require(record["medium"] == "photo", path)
    licence(record)
    author = record["source"]
    require(author.strip() and not re.search(r"[|`\n]", author), path)
    link(record["url"])
    with Image.open(root / path) as im:
        require(im.format == "WEBP" and im.mode == "RGBA", path)
        alpha = im.getchannel("A")
        require(
            alpha.getbbox() == (0, 0, *im.size) and alpha.getextrema()[0] == 0,
            f"{path}: trim transparent margins and check alpha",
        )
        return list(im.size)


def catalogue(root=ROOT, audit=False):
    manifest = read("manifest.json", root)
    geometry = read("geometry.json", root)
    names = read("names.json", root)
    style = read("style.json", root)
    require(
        isinstance(style, dict)
        and "paper_halo" in style
        and style["paper_halo"] is False,
        "Set paper_halo to false at the top level of style.json",
    )
    birds = {p.relative_to(root).as_posix() for p in (root / "birds").glob("*.webp")}
    perch = "perches/banksia-branch.webp"
    require(
        set(manifest) == birds | {perch} and (root / perch).is_file(),
        "Manifest and files disagree",
    )
    check_photo(root, perch, manifest[perch])
    require(manifest[perch]["region"] == "oceania", perch)
    require(set(geometry) == birds, "Geometry and files disagree")
    legacy = read("tools/legacy-sizes.json", root)
    variants = {}
    rows = []
    found = {}
    for path in sorted(birds):
        stem = re.sub(r"-\d+$", "", Path(path).stem)
        require(re.fullmatch(r"[a-z]+(?:-[a-z]+)+", stem) and names[stem].strip(), path)
        variants.setdefault(stem, set()).add(path)
        r = manifest[path]
        pose = r["pose"]
        require(pose in {"branch", "flight", "ground", "water"}, path)
        require(r["direction"] in {"left", "right", "forward"}, path)
        found.setdefault(stem, set()).add(pose)
        require(
            check_photo(root, path, r) == geometry[path]["cut"],
            f"{path}: stale cut dimensions",
        )
        x, y, right, bottom = geometry[path]["box"]
        require(0 <= x < right <= 1 and 0 <= y < bottom <= 1, path)
        span, zoom = check_size(root / path, geometry[path], legacy.get(path), r)
        if audit and (span < 800 or zoom > 1 or max(geometry[path]["cut"]) > 1200):
            print(
                f"{path}: box {span:.0f} px, Spotlight {zoom:.2f}x, longest side {max(geometry[path]['cut'])} px"
            )
        author = r["source"]
        source = link(r["url"])
        creator = link(r["profile"]) if "profile" in r else source
        credit = f"[`{author}`]({creator})"
        if "notice" in r:
            credit += " " + r["notice"]
        rows.append(
            f"| [{names[stem]}]({path}) | {pose} | {credit} | [Full photo]({source}) | "
            f"[{r['licence']}]({link(r['licence_url'])}) |"
        )
    for key, paths in variants.items():
        check_variants(key, paths)
    require(set(found) == set(names), "Check names.json against the bird filenames")
    return found, credits_table(rows, manifest, perch), len(birds)


def check_variants(key, paths):
    expected = {f"birds/{key}.webp"} | {
        f"birds/{key}-{i}.webp" for i in range(2, len(paths) + 1)
    }
    require(
        paths == expected,
        f"{key}: missing or misnumbered variants {sorted(expected ^ paths)}",
    )


def credits_table(rows, manifest, perch):
    plant = manifest[perch]
    header = f"""# Photographers and sources

Thank you to the photographers who shared these birds. Open a bird for its cut-out or **Full photo** for the original photograph and its attribution. The photographer link goes to the credited source when a separate profile has not been verified.

We mask backgrounds, soften edges, crop and resize the photographs. A display may mirror them. Each adaptation keeps the licence shown below. See the [collection terms](LICENSE.md).

The empty frame shows a [Scarlet Banksia]({perch}) (*Banksia coccinea*) photographed by [{plant["source"]}]({link(plant["url"])}), [{plant["licence"]}]({link(plant["licence_url"])}). We masked the background, faded the stem, cropped and resized the photograph.

| Bird | Pose | Photographer | Source | Licence |
| --- | --- | --- | --- | --- |
"""
    return header + "\n".join(sorted(rows)) + "\n"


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


def snapshot(root):
    def digest(paths):
        h = hashlib.sha256()
        for p in sorted(paths):
            h.update(p.relative_to(root).as_posix().encode() + b"\0")
            h.update(hashlib.sha256(p.read_bytes()).digest())
        return h.hexdigest()

    table = (
        (root / "README.md")
        .read_text()
        .split("<!-- coverage -->")[1]
        .split("<!-- /coverage -->")[0]
    )
    return (
        json.dumps(
            {
                "coverage": hashlib.sha256(table.encode()).hexdigest(),
                "inputs": digest(
                    [
                        root / "names.json",
                        root / "manifest.json",
                        root / "gallery/paper.webp",
                        *(root / "birds").glob("*.webp"),
                    ]
                ),
                "galleries": digest(
                    p
                    for p in (root / "gallery").iterdir()
                    if p.suffix in {".html", ".md"}
                    or re.fullmatch(r"[a-z-]+-\d\d.webp", p.name)
                ),
            },
            indent=2,
        )
        + "\n"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument(
        "--coverage", type=Path, help="Private BirdWeather aggregate CSV"
    )
    parser.add_argument(
        "--audit", action="store_true", help="List resolution and enlargement warnings"
    )
    args = parser.parse_args()
    check_pack(ROOT, args.coverage, args.write, args.audit)
    record = ROOT / "tools/generated.json"
    if not record.exists() or record.read_text() != snapshot(ROOT):
        print("Pending maintainer review: gallery inputs, sheets or coverage changed.")


def check_pack(root, counts=None, write=False, audit=False):
    found, credits, count = catalogue(root, audit)
    readme = (root / "README.md").read_text(encoding="utf-8")
    start, end = "<!-- coverage -->", "<!-- /coverage -->"
    require(
        readme.count(start) == readme.count(end) == 1
        and readme.index(start) < readme.index(end),
        "Coverage markers",
    )
    table = readme.split(start)[1].split(end)[0].strip().split("\n\n", 1)[1]
    if counts:
        table = coverage(counts, found)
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
        target = root / path
        if write:
            target.write_text(content, encoding="utf-8")
        else:
            require(
                target.read_text(encoding="utf-8") == content,
                f"Stale {path}. Run with --write",
            )
    if not counts:
        print(
            "Contributor check only. Run tools/maintain.py --check to verify coverage and galleries."
        )
    print(f"Checked {count} photographs of {len(found)} species")


if __name__ == "__main__":
    main()
