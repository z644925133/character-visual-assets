# Production guide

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
