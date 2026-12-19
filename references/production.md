# Production guide

[Shot brief](#shot-brief) · [Pick the base image](#pick-the-base-image) · [Reuse a wardrobe across variants](#reuse-a-wardrobe-across-variants) · [Compare visible outlines when useful](#compare-visible-outlines-when-useful) · [Review and retest](#review-and-retest) · [Package a version](#package-a-version) · [Share an example](#share-an-example)

[简体中文](production.zh-CN.md)

Use the sections relevant to the current shot. Assign a neutral character code and store any identity mapping separately.

## Shot brief

- **Deliverable** — Character code, version, purpose, aspect ratio, and style.
- **Keep** — Defining features, silhouette, proportions, and approved reference IDs.
- **Change** — View, expression, outfit, pose, lighting, or setting. Include natural secondary changes.
- **Frame** — Camera position, eye line, gesture, occlusion, prop placement, and light direction.
- **Record** — Ordered input IDs, each input's role, actual instructions, tool, visible settings, initial output, revisions, and review decision.
- **Permissions** — Internal use, approved channels, or unresolved. Store evidence separately with restricted access.

## Pick the base image

| Task | Start with | Inspect |
| --- | --- | --- |
| Head turn or expression | Closest approved portrait | Gaze, silhouette, lips, and unwanted mirroring |
| Full body or outfit | Approved standing image, plus clothing reference if needed | Proportions, balance, hands, feet, fabric, and occlusion |
| Action or environment | Selected pose or matching camera setup | Joints, contact points, scale, shadows, and light direction |
| Group shot | Separate reference for each person | Relative positions, gaze, gestures, and outfit ownership |
| Sequence | Base for this shot and the preceding selected frame | Prop orientation, relative positions, styling, and background |

Judge stylized proportions, outlines, colors, and shapes against the design sheet. Specify whether left and right refer to the character or the frame. Record shot order separately from the images used to generate each shot.

> Use [image A] as the base. Preserve [features and framing]. Use [image B] only for [specific detail]. Change [one element] so that [observable result]. Allow [natural secondary changes]. Return one standalone still in [aspect ratio].

Omit references that were not supplied.

## Reuse a wardrobe across variants

1. **Face.** Use a selected portrait to preserve two distinguishing features, such as eyelid shape and lip contour. State gaze and fringe direction separately. A hairstyle can change without a change of identity.
2. **Body.** Use the matching standing or posed view for each version. Record shoulder, waist and hip widths or head-to-body proportions when visible. Label supplied height and circumferences with units and source. A target circumference cannot determine a unique profile. Keep conflicting targets separate until resolved.
3. **Outfit.** Assign a stable garment ID. Describe neckline, sleeve attachment, seams, material and hem. Reuse the same ID across wearers. Change the cut or fabric under a new ID when it is a distinct design.
4. **Combination.** Apply the outfit to each version's own base. Keep view, pose, framing and light stable. Compare first against the same version, then across versions. Use an existing profile to check depth. If only a drawing or a front view exists, mark the reconstructed angle as inferred.

> Keep the stance and proportions from B4. Use F2 for the eyes and lip line. Take only the collar, button spacing and tapered hem of jacket G8 from the wardrobe photo. Let the sleeves crease at the wrists. Keep the camera fixed. Return a single front view.

For one edit, give a short note. For a batch, the [wardrobe CSV](../templates/wardrobe.csv) adds optional fields to the same six required columns. Keep the basic CSV for earlier bundles. Use the summary for per-panel results on a sheet with multiple variants. Store any ID-to-source mapping privately.

| Optional fields | What to record |
| --- | --- |
| `variant`, `view` | Design version and view, including which way the subject faces |
| `face_ref`, `body_ref`, `outfit_ref` | Stable reference IDs. Record actual ordered inputs separately in `reference` |
| `source_type`, `revision_of` | Direct edit, sketch interpretation or inferred view. Link a revision to the preceding output ID |
| `face_check`, `silhouette_check`, `garment_check` | For each, write pass, revise or unverified with a short reason. Keep the user's approval status separate |

In a hypothetical jacket review, F2's gaze holds, G8's collar and hem match, but a bag hides the waist. Leave the waist unverified. Recheck without the bag only if waist shape matters to the brief. Keep the original and assign the retest a new ID.

## Compare visible outlines when useful

Use [compare_silhouette.py](../scripts/compare_silhouette.py) for high-contrast, aligned stills. Inspect both images first. Choose the same two visible vertical landmarks for the top and bottom of each box. Exclude captions, arms, hair or props that cross the measured edge. Use one panel at a time. Skip the measurement when pose, perspective or clothing obscures the shape of interest.

```sh
python3 scripts/compare_silhouette.py before.png after.png --box 30 20 630 820 --after-box 15 10 315 410 --band .40 .45
python3 scripts/compare_silhouette.py before.png after.png --box 20 30 280 830 --band .35 .40 --edge left --baseline .50 .54
```

- Replace the example coordinates. Boxes are left, top, right, bottom in oriented pixels, excluding the last column and row at the right and bottom boundaries. If omitted, the full frame supplies the span. The second image inherits the first box unless overridden. Bands are fractions of box height and need at least three rows.
- Default mode measures median silhouette width. For a profile, select the outward edge and a separate baseline band. The result is the difference between median edge positions, positive when the target extends outward. Each value is divided by its box height. `delta_pp` is after minus before in percentage points.
- Foreground defaults to grayscale below 150. Use `--light` for light-on-dark and `--cutoff N` to adjust contrast for both inputs. Missing, clipped or disconnected spans require a clearer region or manual review. Check sensitivity near the chosen cutoff.
- Record the settings and visible change. Fabric thickness and drape affect the outline. Never translate it into physical measurements or an automatic verdict on identity or fit.

## Review and retest

- Check the requested change and the areas most likely to drift. Flag hidden details as unverified. Stop once the result meets the brief.
- To test reuse, choose a relevant outfit, pose, or setting. Change one factor and keep other controllable conditions stable.
- When comparing methods, retain each first result and hide method labels during review. Report usable results and the total number attempted. A curated gallery cannot establish a first-pass success rate.
- Compare positions only at similar framing, angle, and pose. Normalize distances against a common visible span after resizing. Matching positions alone cannot establish visual identity.
- Test new sessions, different models, and group shots separately. State what remains untested.

## Package a version

Use one UTF-8 [index](../templates/index.csv) per character. Fill in all six required fields. Keep extra columns if needed. Combine multiple uses of the same image in one row. Use `unknown` for missing descriptive information and `pending` for an undecided status.

| Field | Meaning |
| --- | --- |
| `character` | One neutral code for this archive |
| `id` | Unique image ID |
| `status` | Review decision from the list below |
| `reference` | Direct input IDs or design source |
| `review_focus` | Intended use and details to verify |
| `path` | Image path relative to the CSV, using forward slashes |

Use `approved`, `provisional`, `scene_trial`, `pending`, `recommended`, `alternate`, `revise`, or `test_only`. Reserve `approved` for explicitly accepted images. Keep an editable [summary](../templates/summary.md) of goals, usage limits, results, and outstanding decisions.

From the skill root, with Python 3.9+ and Pillow installed, run the [archive tool](../scripts/asset_pack.py) against your working folder.

```sh
python3 scripts/asset_pack.py build ../batch/index.csv ../batch/summary.md ../bundle-v1.zip
python3 scripts/asset_pack.py check ../bundle-v1.zip
```

The builder writes only listed stills, `00_asset_index.csv`, and `00_production_summary.md`. It fills in `width_px`, `height_px`, and `sha256`, rejects duplicates and existing outputs, and checks the finished ZIP. The checker accepts a shared outer folder. A Chinese index retains its original column names, status vocabulary, and archive filenames. Use a single language for the reserved headers and statuses within one index.

If the script is unavailable, check accessible files manually and state the limits. Leave older archives unchanged.

## Share an example

Show the workflow and deliverable types by default. When sharing is authorized, select only cleared images and give copies fresh filenames. Inspect embedded metadata, thumbnails, paths, visible text, logos, faces, distinctive settings, and captions. Exclude private names, IDs, prompts, original references, and source records. If the source is still identifiable and confidential, use a text description. Keep internal archives private.

## Offline review pack

For a complete set follow the [series workflow](series.md). Use [series.csv](../templates/series.csv) or an existing basic or wardrobe index. Keep the six required fields. Extra fields are optional. Put one identifier in `group` for each category, a short title in `view`, styling in `look`, and actual purpose in `role`. Enter a local prior ID under `revision_of` only when included. Record excluded sources separately. Give restricted views an `allowed_use` and describe the replacement under `review_focus`.

For an unscaled, lossless crop use the parent ID alone in `reference` and four space-separated integers in `source_rectangle_xywh`. Use the stored image coordinate system from the top left. Leave the rectangle empty for resized or regenerated frames. Record design constraints separately from ordered generation inputs.

Use the following command **instead of** the basic build for an offline gallery. Run it from the project root. Keep the shared archive script and HTML template beside the review script. Supply only existing, authorized notes relative to the index, repeating or omitting the note flag as needed.

```sh
python3 scripts/review_pack.py ../batch/index.csv ../batch/summary.md ../set-v2.zip --note notes/appearance.md --note notes/production.md
python3 scripts/asset_pack.py check ../set-v2.zip
```

The review builder checks crop pixels, bounds and local revision links. The standard check verifies the indexed images. Neither judges likeness. Open `00_Gallery.html` after extraction, search by ID or look, open a frame and pin a reference with **Compare with…**. Inspect the notes and exercise both arrows. Test-only files appear in Archive. Keep the ZIP private.
