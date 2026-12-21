# Contributing to Photo

A single excellent photo is enough. Start with a missing species or a pose that adds something to the current selection. For a replacement, show the two versions on the same paper at Spotlight size. Describe the improvement and any remaining compromise.

## Permission and credits come first

Every submission must meet these licensing and attribution standards. A search filter, a species page or a photographer's usual licence is insufficient.

- Open the individual photograph. Verify its creator and that you may adapt and redistribute it. We accept CC0, documented public domain works, CC BY, CC BY-SA, CC BY-NC and CC BY-NC-SA. Reject NoDerivatives, all rights reserved and unclear terms. Skip a photo if the required credit or other conditions cannot be honoured.
- Record the creator's preferred credit, the permanent page for the full photograph, the exact licence and version, and a link to its terms. Include an author profile when verified, the work's title where supplied, required notices, evidence for a public domain claim and any additional edits. Keep the licence of the source on the cut-out, including ShareAlike where applicable. Check older versions individually.
- Leave watermarks and credits intact. Choose another source if a cut would remove them. Include the source page and date checked in the pull request. Reviewers must check that page before merging. Do not commit the raw photograph or a segmentation model.
- You must have permission to contribute the work under these terms. By contributing you agree to the [collection terms](LICENSE.md) for your own contributions. Each photograph keeps its individual licence.

## Prepare your checkout

Use a development checkout of Fugleramme with your fork cloned into `assets/artwork/photo`. Run the Fugleramme commands below from the **Fugleramme root**. Commit inside the Photo checkout. Confirm the species and sex, the diagnostic markings and the bird's full outline before working on the mask.

## Make a cut-out

1. Choose a photograph with a clear silhouette and room around the tips of the wings and tail. Check the licence on the individual photo, including permission to adapt and redistribute it. Record the photographer, original page, exact licence version and terms URL.
2. Open the largest available original in its correct orientation. Add a transparency mask. Paint white to keep the bird and black to remove the background. A local segmentation model such as IS-Net can supply the first mask. Use the source photograph for the colour layer. No generated feathers, perches or backgrounds.
3. At full size, check the bill, feet, gaps between feathers and spaces between legs. Keep the support under the toes. Fade a branch along its length. For grass, keep the contact area opaque, then let individual blades extend into the fade. Protect the bird on a separate mask and combine the masks by taking the higher opacity at each pixel. For a wash of water or sky, use a broad oval fade centred on the bird. Let the original background fade to transparent before it reaches the frame edges. Check for straight bands of colour above the wings and beside the tail at collage size.
4. Check the result against pale paper at full size and at collage size. Skip the Classic paper halo. A dark line on white plumage often means the edge pixels still contain background colour. Compare them with the original and with feathers a few pixels inside. Lower opacity just along the contaminated edge. Leave true markings, fine plumes and toes alone. If this breaks a feather tip, restore the mask there.
5. Export a transparent PNG. For new photos, aim for 800 px or more along the longer side of the bird's box, with a minimum of 600 px after trimming and import. The importer caps the whole image at 1200 px. Measure the bird separately so a wide wash or long perch cannot make a small source pass.
6. Check the finished photo in Spotlight at 1920 × 1080 with no frame margin. The bird's box can reach 648 px and the whole cutout can reach 756 px along its longer side. As a rule, choose a source that needs no enlargement.
7. Judge focus at that size even when the photo meets both limits. Look for clear detail around the eye, bill and head. Blurred wings can convey motion. Make an exception to the size limits only after looking at the result in Spotlight. Note what makes the photo worth keeping, such as unusually crisp detail or a strong sense of movement.

The finished cut-outs are reproducible inputs to the renderer. The original downloads, intermediate masks and manual selections are not in this repository. Expect another cut of the same source to differ.

## File the photograph

For example, to practise with [Pierre Tellier's magpie](https://www.inaturalist.org/photos/445200983), save your cut as `bird.png` and run this from the repository root.

```sh
uv run tools/add_bird.py bird.png --style photo --species "Gymnorhina tibicen" \
  --source "Pierre Tellier" --url https://www.inaturalist.org/photos/445200983 \
  --pose ground --preview /tmp/magpie.png --no-detect --dry-run
```

Confirm the species in the picker. A dry run writes the preview and prints the next filename without adding a bird to the pack. This photograph already ships as variant 3. For a new photograph, substitute its details and omit `--dry-run`. Save the bird box in the browser editor. The tool supplies the filename, WebP, source, URL and pose. Complete that file's entry in [manifest.json](manifest.json) by hand. For example, the existing magpie has this record.

```json
{
  "birds/gymnorhina-tibicen-3.webp": {
    "source": "Pierre Tellier",
    "url": "https://www.inaturalist.org/photos/445200983",
    "pose": "ground",
    "medium": "photo",
    "licence": "CC BY 4.0",
    "licence_url": "https://creativecommons.org/licenses/by/4.0/",
    "direction": "left"
  }
}
```

- Keep `medium` set to `photo` for compatibility with the Photo prototype.
- Use `ground`, `branch`, `flight` or `water` for the visible pose. A bird gripping a branch with its wings open is on a branch. Use these labels consistently even if your layout ignores pose.
- Record `left`, `right` or `forward` as seen in the unmirrored cut-out. A front view or ambiguous heading is `forward`. The renderer decides whether to mirror a bird.

Add the common name to [names.json](names.json) under the scientific filename stem without its variant number. The pack tool generates [ATTRIBUTION.md](ATTRIBUTION.md) from these names and the manifest. Use `profile` for a verified creator URL and `notice` for extra credit or licence information.

## Compare poses

Reopen a saved box with `uv run tools/bird_box.py assets/artwork/photo/birds/gymnorhina-tibicen-3.webp`. The box controls scale and centre. It does not crop the image. Exclude scenery and keep the box centred on the bird.

For a side view, compare bill tip to tail tip, excluding trailing feet. For two similar head angles of the same species, compare eye to bill tip. A bird flying towards the camera foreshortens that distance. Check its spread wings instead. Hidden landmarks are a reason to judge by eye.

The grounded magpie's [geometry](geometry.json) records a trimmed image of 1200 × 1073 px. Its box spans about 1000 px horizontally and 901 px vertically. The renderer therefore gives the plate 1200 / 1000 = 1.2 times the bird's nominal size.

To compare poses, divide the eye-to-bill distance by the longer side of each box. Measure in pixels on the trimmed, unmirrored WebP, starting at the top left. For example, these two Australian Magpies have similar head angles.

| Plate | Eye centre | Bill tip | Distance / box span |
| --- | --- | --- | --- |
| [On the rail](birds/gymnorhina-tibicen.webp) | (212, 64) | (444, 64) | 232 / 1105 ≈ 0.21 |
| [On grass](birds/gymnorhina-tibicen-3.webp) | (264, 52) | (52, 40) | 212 / 1000 ≈ 0.21 |

Only the box and crop dimensions go into `geometry.json`. The landmarks guide the editor. The frame handles size differences between species separately using compressed body mass.

After a recut, check the box again, even if the dimensions stayed the same. Restart the preview to pick up changes. Use `tools/preview_plates.py` with the saved file and other birds. On [supported versions of Fugleramme](README.md#compatibility), the importer's `--preview` also reads [style.json](style.json) and shows the cut-out without extra feathering or paper colour correction.

## Try it without a detector

From the repository root with [uv](https://docs.astral.sh/uv/) installed, render four specific plates.

```sh
birds=assets/artwork/photo/birds
uv run tools/preview_plates.py /tmp/photo-preview \
  "$birds/gymnorhina-tibicen-3.webp" "$birds/anas-platyrhynchos-4.webp" \
  "$birds/malurus-cyaneus-2.webp" "$birds/cacatua-galerita-3.webp"
```

Open `/tmp/photo-preview/web.png` and `panel.png` for the paper and dithered views. Change the magpie to `gymnorhina-tibicen-2.webp` to see it flying. Specifying files bypasses the daily choice of variant. On a running frame, select **Display → Artwork → Photo**. Only species in this folder can appear.

## Before opening a pull request

- [ ] Verify the species, scientific filename and diagnostic markings. Number variants consecutively from the base filename, then `-2`, `-3` and so on.
- [ ] Check the individual photo page again. Supply the date checked, photographer, full source, licence, required notices and any verified profile.
- [ ] Check focus and the bird's span in Spotlight. Document any approved exception below 600 px in the manifest's `quality_note` and explain it in the pull request.
- [ ] Inspect toes, perches, feather gaps, fringes and wash edges on paper. Compare a replacement with the previous version.
- [ ] Check the pose, unmirrored direction, trimmed dimensions and bird box. Compare eye-to-bill proportions across similar poses.
- [ ] Test Spotlight and a collage with neighbours and two-line labels. Attach a credited paper preview.
- [ ] From the Photo root, run `uv run tools/check.py --write`, then `uv run tools/check.py --audit`. Review the diff for the WebP, manifest, names, geometry, credits and inventory.

A pending gallery or coverage message is expected after artwork changes. [Maintainers](MAINTAINING.md) handle those steps with private data. Keep originals, masks, rankings and model files out of the submission.
