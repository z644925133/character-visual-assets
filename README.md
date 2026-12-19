# Character Visual Assets

**v1.4** · **English** · [简体中文](README.zh-CN.md)

An Agent Skill for building a reusable set of character stills. Start with an approved image, vary the pose or outfit, and check whether the next shot still reads as the same person. Use it with realistic portraits, illustrations, or stylized designs.

[Quick start](#quick-start) · [Skill](SKILL.md) · [Production guide](references/production.md) · [Asset index](templates/index.csv) · [Review template](templates/summary.md)

## From one board to a complete set

Ask for a template to see one board first. Try changes on individual frames and select features independently. Ask for a full set to expand the chosen version into reusable views and an offline comparison gallery.

> Start a new version using only my original photos and the selected standing posture. Keep the original hair and complexion. Take only the movement from the walking reference. Deliver the full set and label inferred angles.

[Step-by-step workflow](references/series.md) · [Build a review ZIP](references/production.md#offline-review-pack) · [Extended CSV](templates/series.csv)

## One garment, several designs

Give the portrait, body reference and garment separate IDs. Reuse the same jacket across two builds while keeping each figure's original stance. A jacket can match perfectly even when the wrong face or proportions slip in.

> Use $character-visual-assets to fit jacket G8 to both standing references. Keep each model's face, hair, proportions and pose. Use the jacket photo only for the garment. Compare the front and available profile views, flag hidden details and keep revisions separate.

Check identity, silhouette and garment individually. The optional [wardrobe index](templates/wardrobe.csv) records each result and its parent image. For comparable views on a plain background, [measure visible outlines](references/production.md#compare-visible-outlines-when-useful) locally. The original six-column index still works.

## Visual walkthrough

These **12 AI-generated stills** show four ways to check continuity. Each set isolates a different design question.

### 01 · Head direction and gaze

| Front | Three-quarter view | Profile |
| :---: | :---: | :---: |
| ![Front view with eyes on the camera](docs/images/view-front.webp) | ![Head turned to the right of the frame, eyes still on the camera](docs/images/view-turn.webp) | ![Profile looking to the right of the frame](docs/images/view-profile.webp) |

In the middle image, the head turns while the eyes stay on the camera. In the profile, the gaze follows the turn. **Describe head direction and gaze separately** to distinguish a sidelong glance from looking straight ahead.

Check eye shape and the line of the lips from the front. In profile, compare the relative positions of the nose, lips, and chin. Let the far eye disappear naturally.

### 02 · The same pose in three outfits

| Base outfit | Everyday wear | Sportswear |
| :---: | :---: | :---: |
| ![Orange sleeveless top, long navy skirt and sandals](docs/images/look-skirt.webp) | ![Blue cardigan, straight-leg jeans and white shoes](docs/images/look-denim.webp) | ![Two-tone shirt, green shorts and striped socks](docs/images/look-sport.webp) |

The waistband appears lower in the jeans. Before you adjust the body, **compare the shoulders, fingertips, and soles** across all three frames. Different garments sit at different heights on the same body.

> **Try this edit** — Start from the full-length standing reference. Keep the face, shoulder width, hand positions, stance, and camera angle. Change the outfit to a pale blue short-sleeved cardigan over a white tee, straight-leg jeans, and white shoes. Let the knit drape naturally. Keep both soles on the ground and leave space above the head and below the feet.

### 03 · Weight and stride

| Seated | Long stride | Relaxed walk |
| :---: | :---: | :---: |
| ![Seated on a bench with one hand on the knee and one on the seat](docs/images/motion-seated.webp) | ![Wide step with a pronounced arm swing and flowing skirt](docs/images/motion-stride.webp) | ![Shorter step with the arms closer to the body](docs/images/motion-step.webp) |

Compare the two walking poses. As the step shortens, the arms swing less and the skirt settles closer to the legs. Use the longer stride to suggest urgency and the shorter one for an unhurried walk.

For the seated pose, inspect the contact points. Does the supporting hand rest on the bench? Does the fabric fall naturally over the knees?

### 04 · A change of expression across three shots

| Writing | Looking up | A small smile |
| :---: | :---: | :---: |
| ![Looking down at the page with a pen in the right hand](docs/images/shot-write.webp) | ![Looking up, still holding the pen](docs/images/shot-pause.webp) | ![Holding eye contact with a slight closed-mouth smile](docs/images/shot-smile.webp) |

Look at the face first. The gaze lifts from the page, then the corners of the mouth rise and the lower eyelids tighten slightly. Now cover the face and compare the pen grip, notebook binding, buttons, and window frame.

**To revise the smile**, start with the middle frame. It already has the right head angle, framing, and props. Only the expression needs to change. This comparison covers stills. Motion and lip sync require separate tests.

## Quick start

1. Download or clone this repository. Keep the folder containing `SKILL.md` and its subfolders together under the name `character-visual-assets`.
2. Place the folder in your client's skills directory, or supply the skill and supporting files to a session that can read them.
3. Provide reference images you have permission to use. Choose one of the prompts below.

**Create a view**

> Use $character-visual-assets to select a close-up as the reference. Identify two defining features, then create a three-quarter view. Return the images separately and flag any details hidden by the turn.

**Review an existing sequence**

> Use $character-visual-assets to compare these three frames in order. Check appearance, gaze, hands, and props. Identify the most distracting discontinuity and recommend a starting frame for a revision. Review only.

| Task | Input | Deliverable |
| --- | --- | --- |
| Establish a design | Brief or selected image | Reference still and defining traits |
| Change an outfit or expression | Base image and requested change | New still and a short change note |
| Review continuity | Related frames in order | Specific discrepancies, fixes, and open questions |
| Archive a version | Selected images, index, and summary | Verified ZIP and editable notes |

The host client provides image generation and editing. Without image tools, use the skill for reference selection, review, and edit instructions. The archive checker verifies files. A reviewer still needs to assess visual quality and usage rights.

## Optional local tools

The archive and silhouette tools use Python 3.9+ and Pillow. The workflow itself needs neither. Run these commands from the repository root.

```sh
python3 -m pip install Pillow
python3 -m unittest discover -s tests -v
```

Create a working folder outside the repository, such as `../batch/`. Copy the [CSV index](templates/index.csv) and [summary](templates/summary.md) into it. Fill in the summary and add one row per image. Use paths relative to the CSV.

```csv
character,id,status,reference,review_focus,path
A,001,approved,design,Front silhouette,images/front.png
A,002,pending,001,Three-quarter view and occlusion,images/angle.png
```

```sh
python3 scripts/asset_pack.py build ../batch/index.csv ../batch/summary.md ../bundle-v1.zip
python3 scripts/asset_pack.py check ../bundle-v1.zip
```

The tool records dimensions and SHA-256 hashes for the listed PNG, JPEG, or WebP stills. It rejects duplicate images and refuses to overwrite an existing archive. The read-only check also supports earlier Chinese-language bundles.

## Privacy

Both tools run locally without network requests. ZIPs retain the original image bytes, embedded metadata, index, and notes. Review the content and permissions before sharing any examples. Keep source material and working archives outside public repositories.
