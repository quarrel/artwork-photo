# Photos for Fugleramme

[![Fugleramme kiosk showing a Noisy Miner in the spotlight surrounded by 18 other birds](gallery/kiosk.png)](gallery/kiosk.png)

<sub>The photos in action on a 1920 × 1080 kiosk with live BirdNET-Go detections. This prototype renderer preserves white plumage and adds space between birds. [Photographers, originals and licences](ATTRIBUTION.md).</sub>

An optional collection of photographic bird cut-outs for [Fugleramme](https://github.com/arnegiacomo/fugleramme). A bird might be banking in flight, gripping a twig or lifting off the water. While Fugleramme's amazing `classic` look is wonderful, the artists were limited in their subject access compared to modern talented photographers who can capture birds in new and amazing ways with incredible detail. This project aims to bring some of that dynamism while retaining the essence of Fugleramme's character. The bird pixels come from the original photograph with no generative editing of the photos. We edit the mask by hand where needed and keep a little of the surroundings where they help the pose read naturally.

[<img src="birds/oriolus-sagittatus.webp" alt="Olive-backed Oriole on a branch" width="22%" align="middle">](ATTRIBUTION.md) [<img src="birds/eolophus-roseicapilla-3.webp" alt="Galah on a branch" width="19%" align="middle">](ATTRIBUTION.md) [<img src="birds/trichoglossus-moluccanus-2.webp" alt="Rainbow Lorikeet in flight" width="49%" align="middle">](ATTRIBUTION.md)

<sub>Olive-backed Oriole by Andrew Allen, CC BY 4.0. Galah by PotMart186, CC BY-SA 4.0. Rainbow Lorikeet by Caroline Jones, CC BY 2.0. Backgrounds masked and images resized. [Originals, credits and licences](ATTRIBUTION.md).</sub>

**This collection is for non-commercial use only.** The [terms](LICENSE.md) explain what is covered. Each image keeps its own licence. Thank you to the photographers whose timing, patience and generosity make these close views of birds possible.

## Coverage

What share of the birds heard in 2025 could we illustrate? **Detections covered** counts every bird detection in [BirdWeather](https://www.birdweather.com/). **Species covered** counts each detected species once. [Method and limitations](COVERAGE.md).

**[Gallery](gallery/oceania.md)** · Choose a continent below to see the birds we can illustrate from its estimated top 100.

<!-- coverage -->
**343 photographs of 248 species**

| Continent | Detections covered | Species covered |
| --- | ---: | ---: |
| [Oceania](gallery/oceania.md) | 90.7% | 19.4% |
| [Africa](gallery/africa.md) | 64.9% | 12.8% |
| [Asia](gallery/asia.md) | 76.7% | 12.8% |
| [Europe](gallery/europe.md) | 94.1% | 17.0% |
| [North America](gallery/north-america.md) | 84.1% | 9.7% |
| [South America](gallery/south-america.md) | 50.1% | 6.2% |
<!-- /coverage -->

## Install

The photo collection is completely optional. It needs no photo service, account or segmentation software on the frame. Only birds with matching artwork can appear. Keep Classic available so you can switch back.

### Raspberry Pi with Fugleramme v1.4.0 or later

Clone the pack into the frame's data folder on the Pi.

```sh
git clone --depth 1 https://github.com/quarrel/artwork-photo.git ~/fugleramme/detector/data/artwork/photo
```

Alternatively if you don't like the terminal: Download [the zip](https://github.com/quarrel/artwork-photo/archive/refs/heads/main.zip), unpack it and rename the `artwork-photo-main` folder to `photo`. Then copy it to `~/fugleramme/detector/data/artwork/` on the Pi. Create the `artwork` folder if it's missing.

Photo should then show up under **Display → Artwork** on the admin page, without a restart. To get new photos later, run `git -C ~/fugleramme/detector/data/artwork/photo pull --ff-only`, or re-download the zip and replace the folder. If you want to remove it, switch to Classic and delete the `photo` folder.

### Docker, or Fugleramme v1.3.0 and earlier

From a Fugleramme source checkout, clone the pack into an unused style directory.

```sh
git clone --depth 1 https://github.com/quarrel/artwork-photo.git assets/artwork/photo
```

Alternatively, unpack the repository there. Check that `assets/artwork/photo/manifest.json` exists directly inside the style directory. Avoid nesting another directory inside `photo`.

For Docker, keep the pack outside the container. Clone it next to your Compose file as `artwork-photo`. Add this entry to the Fugleramme service's existing volumes, keeping the data volume and other settings.

```yaml
volumes:
  - ./artwork-photo:/app/assets/artwork/photo:ro
```

Recreate the container after changing its mounts. For a source installation restart Fugleramme. Open the admin page and choose **Display → Artwork → Photo**. A bird with several photographs can look different on different days.

To update a clone, run `git -C assets/artwork/photo pull --ff-only` from the Fugleramme checkout, or `git -C artwork-photo pull --ff-only` beside the Compose file. Restart Fugleramme after updating. To remove the pack, choose Classic first, then remove the mount or move the pack outside the artwork directory.

## Compatibility

Tested with [Fugleramme a8cf822](https://github.com/arnegiacomo/fugleramme/tree/a8cf822). Photo sets `"paper_halo": false` in [style.json](style.json) to preserve pale feathers and the soft edges of the cut-outs. Fugleramme v1.2.0 and earlier ignore this file and can mistake white plumage for paper.

[manifest.json](manifest.json) maps each file to its source and metadata. [geometry.json](geometry.json) supplies the measured bird boxes. Extra spacing, inward-facing birds and pose-aware placement depend on the renderer.

## Help improve Photo

[Contribution guide](CONTRIBUTING.md) · [Credits](ATTRIBUTION.md) · [Terms](LICENSE.md)

Every photograph must pass a licence, attribution and visual review. Missing species reports or a link to your favourite photo of a species, are useful too. Include the scientific name and region. Please leave out exact station locations and private detector details.
