# Coverage by continent

[Photo coverage table](README.md#coverage) · [BirdWeather Data Explorer](https://app.birdweather.com/data) · [GraphQL API](https://app.birdweather.com/api/index.html)

Thank you to BirdWeather and the people who run its listening stations. The figures are our own calculations from BirdWeather aggregates, retrieved on 14, 15 and 21 December 2026 for the 2025 calendar year (UTC). We use the six regions offered by the explorer. Australia is in Oceania.

## How to read the table

- **Detections covered** is the percentage of bird detections for species with at least one photograph. Repeated calls count. A frequently detected bird can account for a large share.
- **Species covered** is the percentage of distinct BirdWeather species detected in the region with at least one photograph. A rare visitor counts as much as a regular. Additional poses do not affect either measure.

The API counts detections classified as avian, with its default station filters. We impose no additional confidence threshold. Coverage depends on which stations were active, their locations, identification errors and recording habits. A missing species in one garden can be common elsewhere. These percentages cannot predict the mix on an individual frame.

## Reproducing the calculation

For each continent, use the BirdWeather `detections` query with `continents` set to the continent name in a one-element list, `classifications` set to `["avian"]` and a period from `2025-01-01T00:00:00Z` to `2025-12-31T23:59:59Z`. Request only `totalCount` and `speciesCount`. Repeat with `speciesIds` restricted to the collection. Match scientific names including Fugleramme aliases and verify each match. Divide each restricted count by its unrestricted counterpart and round the percentage to one decimal place.

The baseline stays at 2025 when new artwork arrives. The source service may revise historical records. Maintain the original denominators locally and review any revisions before changing the baseline. No raw counts, species IDs, station lists or recordings are distributed with this pack.

On 21 December, repeating the earlier Asia query returned fewer 2025 detections and species. The table uses the updated counts for covered birds and keeps the original regional totals. This explains the lower percentage for Asia despite the larger collection.

## Updating coverage

See the [maintenance checklist](MAINTAINING.md) for the combined coverage, credits and gallery build.

Contributors can run the normal pack checks offline without BirdWeather data. Maintainers update the comparison after adding or removing species. A replacement photo or additional pose needs no new query.

Keep the private aggregate file outside the repository. It contains one row per continent with the columns `continent,inventory,total,covered,species,matched`. The inventory is the SHA-256 digest of the sorted keys in `names.json`, joined by line feeds without a trailing newline, encoded as UTF-8. The checker rejects a stale inventory or an incomplete set of continents.

```sh
uv run tools/check.py --write --coverage /path/to/collect.csv
uv run tools/check.py --coverage /path/to/collect.csv
```

Only the derived percentages go into the README. No API access is needed on the frame.

## Gallery

The [gallery](gallery/oceania.md) shows one photograph per species in regional detection order, skipping birds without artwork. Open `gallery/oceania.html` locally to switch continents, use the arrow keys to turn pages or select **All photos** for alternate poses. Select a bird for its cut-out or the photographer for the original.

BirdWeather's `topSpecies` query takes rectangular map bounds. We use the first 100 avian results for each area over the same 2025 period. A rectangle can include neighbouring countries or omit outlying islands. These estimated rankings are separate from the continent filters used for the coverage percentages.

| Area | South-west (latitude, longitude) | North-east (latitude, longitude) |
| --- | --- | --- |
| Oceania | -52, 110 | 1, 179.99 |
| Europe | 36, -11 | 72, 40 |
| North America | 14, -169 | 74, -52 |
| Asia | 1, 60 | 72, 179.99 |
| Africa | -35, -18 | 36, 51 |
| South America | -56, -82 | 12, -34 |

To refresh the galleries after changing photographs, keep a private JSON object outside the repository. Each key is a continent name from the table and each value is an ordered list of 100 unique scientific names in Fugleramme filename form, including species without photographs. Resolve aliases before matching. With Google Chrome installed, run the following command.

```sh
uv run tools/gallery.py /path/to/gallery.json
```

The generator reads the pack locally and renders the GitHub sheets from the same interactive pages. Only matching artwork appears in the galleries. The complete rankings stay outside the pack.
