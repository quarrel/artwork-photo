# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright", "pillow>=11,<13"]
# ///
"""Prepare all generated files together, or compare them without writing."""

import argparse
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

from check import ROOT, check_pack, require, snapshot

from gallery import REGIONS, build, slug


def outputs(root):
    files = {Path("ATTRIBUTION.md"), Path("README.md"), Path("tools/generated.json")}
    for region in REGIONS:
        stem = slug(region)
        files.update(Path("gallery") / (stem + suffix) for suffix in (".html", ".md"))
        files.update(
            p.relative_to(root)
            for p in (root / "gallery").glob(stem + "-[0-9][0-9].webp")
        )
    return files


def maintain(root, data, check):
    for file in ["collect.csv", "gallery.json"]:
        require((data / file).is_file(), f"Missing private {file}. See MAINTAINING.md")
    with TemporaryDirectory() as tmp:
        stage = Path(tmp)
        for folder in ("birds", "perches"):
            shutil.copytree(root / folder, stage / folder)
        for name in (
            "README.md",
            "geometry.json",
            "manifest.json",
            "artwork.json",
            "names.json",
            "gallery/paper.webp",
            "tools/legacy-sizes.json",
        ):
            (stage / name).parent.mkdir(exist_ok=True)
            shutil.copyfile(root / name, stage / name)
        check_pack(stage, data / "collect.csv", write=True)
        build(stage, data / "gallery.json")
        (stage / "tools/generated.json").write_text(snapshot(stage))
        expected = outputs(stage)
        obsolete = outputs(root) - expected
        changed = sorted(
            p
            for p in expected
            if not (root / p).exists()
            or (stage / p).read_bytes() != (root / p).read_bytes()
        )
        for p in changed:
            print("Update", p)
        for p in sorted(obsolete):
            print("Remove", p)
        if check and (changed or obsolete):
            raise SystemExit("Stale outputs. Run uv run tools/maintain.py")
        for p in changed:
            shutil.copyfile(stage / p, root / p)
        for p in obsolete:
            (root / p).unlink()
        print(
            "Verified credits, inventory, coverage and six galleries. Review artwork and git diff before publishing."
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = args.data_dir
    if data is None:
        config = ROOT / ".photo-data"
        if not config.is_file():
            parser.error(
                "Supply --data-dir or configure .photo-data per MAINTAINING.md"
            )
        data = ROOT / config.read_text().strip()
    maintain(ROOT, data, args.check)


if __name__ == "__main__":
    main()
