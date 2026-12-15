# Maintaining Photo

Start with the [contributor checklist](CONTRIBUTING.md#before-opening-a-pull-request). Check each original page and review the photo on paper before accepting it. A licence string or a high resolution cannot establish permission or sharpness.

## What needs updating?

| Change | Check by hand | Generated files |
| --- | --- | --- |
| Add or remove a species | Scientific name and aliases, private 2025 comparison | Credits, inventory, coverage, matching galleries |
| Add or replace a pose | Numbering, credit, direction, crop, bird box and scale | Credits, inventory and matching galleries |
| Recut an image | Mask and geometry even if dimensions stayed the same | Matching sheets when the visible plate changed |
| Correct a name or credit | Source, licence and notices | Credits and matching galleries |

## Prepare once

Install uv and Google Chrome. Keep the [aggregate CSV and gallery rankings](COVERAGE.md#updating-coverage) together outside this checkout as `collect.csv` and `gallery.json`. Put the directory path alone in the ignored file `.photo-data`, or pass `--data-dir /path/to/private-directory`. Neither input is required for contributors or the frame.

## Finish a batch

1. Run `uv run tools/check.py --write` and `uv run tools/check.py --audit`. Investigate warnings for edited photos. The audit reports boxes under 800 px, enlargement at Spotlight size and exports over 1200 px. The checker recognises previously approved exceptions by exact file and geometry hashes in `tools/legacy-sizes.json`. A replacement gets a fresh assessment. Do not extend this list.
2. If the species set changed, refresh the [private comparison](COVERAGE.md#reproducing-the-calculation) before continuing. Retain the original denominators and review new name matches. Reuse the same CSV for variants and recuts.
3. Run `uv run tools/maintain.py`. It validates the inventory against the CSV and renders all six galleries in a temporary directory before updating changed files. It removes obsolete numbered sheets. The kiosk screenshot and paper are maintained separately.
4. Run `uv run tools/maintain.py --check` for a read-only rebuild and byte comparison. A stale output or invalid input fails the check. Chrome and local fonts can affect the sheets. Investigate unexpected changes before accepting them.
5. Run `git status --short` and `git diff --check`. Review the credits, counts, README links, relevant gallery pages and sheets. Include `tools/generated.json` when changed. It fingerprints public files so contributors can see pending maintenance offline. Check the staged diff for private files.

Run the maintenance tests with `uv run --with pillow --with playwright -m unittest discover -s tools`.
