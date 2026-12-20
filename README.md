<h1 align="center">CastAnchor</h1>
<p align="center"><strong>Change the shot. Keep the character.</strong></p>
<p align="center">
  <strong>English</strong> · <a href="README.zh-CN.md">简体中文</a> ·
  <a href="#quick-start">Quick start</a> · <a href="#try-the-sample">Try the sample</a> ·
  <a href="SKILL.md">Skill v1.4</a>
</p>

An **Agent Skill for character consistency** in AI images. Build a character sheet, compare edits to the face, pose and clothing, then hand off the selected stills in a ZIP with an offline gallery.

| F01 · Front | F02 · Head turned, eyes on camera | F03 · Profile |
| :---: | :---: | :---: |
| ![Front portrait in an orange top](docs/images/view-front.webp) | ![Head turned right while looking at the camera](docs/images/view-turn.webp) | ![The gaze follows the head to the right](docs/images/view-profile.webp) |

**Look at the middle frame.** The head turns, but the eyes stay on the camera. If you want a sidelong glance, start with F02. For a full profile, use F03. All 12 examples on this page are AI-generated stills.

## Quick start

1. Download this repository with **Code → Download ZIP**. Extract it and name the folder containing [SKILL.md](SKILL.md) `character-visual-assets`. Keep its subfolders together in your client's skills directory.
2. Attach references you have permission to use. Your client provides the image generation or editing tools. You can also use the [production guide](references/production.md) for a review.
3. Start with one board. The invocation stays `$character-visual-assets`.

```text
Use $character-visual-assets to create one character sheet.
Give the portrait and the full standing view the most space.
Use my layout example only for composition. Stop after one board.
```

## Change the outfit

| W01 · Original look | W02 · Knit and denim | W03 · Sportswear |
| :---: | :---: | :---: |
| ![Orange top and long skirt](docs/images/look-skirt.webp) | ![Blue cardigan and jeans](docs/images/look-denim.webp) | ![Two-tone tee and shorts](docs/images/look-sport.webp) |

The jeans sit lower than the skirt. **Align the soles, then check the shoulders and fingertips.** A different waistband can make the torso look longer. Check the face, silhouette and garment separately.

> Keep the stance from W01 and the face from F01. Take only the outfit from W02. Keep the camera fixed and leave a little floor below both shoes.

### Keep one change and undo another

| What you want | What to ask for |
| --- | --- |
| A single trial | “Change only the hairstyle. Give me one close-up.” |
| A mix of versions | “Keep the stance from version two. Bring back the hair and complexion from version one. Show both at the same scale.” |
| A clean restart | “Use only the original references. Exclude the previous pack and anything derived from it.” |
| A full set | “Build the selected version. Include separate face and standing references, angles, expressions, poses and outfits. Label inferred views and include the offline gallery.” |

[Full workflow](references/series.md) · [Compare one garment across builds](references/production.md#reuse-a-wardrobe-across-variants) · [Check visible outlines](references/production.md#compare-visible-outlines-when-useful)

## Try the sample

Use the **12 images already in this repository** to try the handoff without generating anything. From the extracted repository root, use Python 3.9+ with Pillow.

```sh
python3 -m pip install Pillow
python3 scripts/review_pack.py docs/sample.csv docs/sample.md ../castanchor-demo.zip
python3 scripts/asset_pack.py check ../castanchor-demo.zip
```

Extract the ZIP and open **`00_Gallery.html`**. Choose **Wardrobe**, open **W02**, then pin **W01** under **Compare with…**. Step through the outfits while the original stays put. Use a fresh output name for another run.

| Inside the ZIP | Purpose |
| --- | --- |
| `images/` | Individual stills, ready to use as references |
| `00_Gallery.html` | Search by ID, pin a reference and compare frames offline |
| `00_asset_index.csv` | Find each image's source, status, dimensions and checksum |
| `00_production_summary.md` | Read the review notes and limits |

[Browse the sample index](docs/sample.csv) · [Read the review notes](docs/sample.md) · [Build your own pack](references/production.md#offline-review-pack)

## More examples

<details>
<summary><strong>Pose · What changes when a stride gets shorter?</strong></summary>

| P01 · Seated | P02 · Long stride | P03 · Short step |
| :---: | :---: | :---: |
| ![Hand resting on a bench](docs/images/motion-seated.webp) | ![Long stride with a wide arm swing](docs/images/motion-stride.webp) | ![Shorter step with arms near the torso](docs/images/motion-step.webp) |

Check the hand against the bench in P01. Compare P02 and P03. As the step shortens, the arms swing less and the skirt settles closer to the legs. Borrow the gesture from a pose reference and keep the build from the standing reference.

</details>

<details>
<summary><strong>Expression · Which frame should the smile start from?</strong></summary>

| E01 · Writing | E02 · Looking up | E03 · Small smile |
| :---: | :---: | :---: |
| ![Looking down at a notebook](docs/images/shot-write.webp) | ![Looking up with the pen in hand](docs/images/shot-pause.webp) | ![A subtle smile at the same desk](docs/images/shot-smile.webp) |

Use E02 to revise the smile. It already has the right gaze and head position. Cover the face and compare the pen grip, buttons, notebook and window frame.

</details>

## Working files

[Basic index](templates/index.csv) · [Series index](templates/series.csv) · [Wardrobe index](templates/wardrobe.csv) · [Review template](templates/summary.md) · [Archive instructions](references/production.md#package-a-version)

The archive checker verifies files, dimensions and hashes. The review builder also checks registered native crops. Judge likeness and continuity visually. Still images alone do not establish video or lip-sync quality.

Keep private batches outside the repository. ZIPs can retain original images, metadata and notes. Review permissions and remove private material before sharing.
