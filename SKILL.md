---
name: character-visual-assets
description: "Create, revise, compare and package reusable character stills. Use for new character templates, single-feature trials, version resets, full sets, angles, expressions, pose or wardrobe transfer, silhouette checks, groups and continuity review. Also match 先出模板、先做一张、两版对比、旧包不参考、制作完整包 in character work. Exclude unrelated retouching, prose, voice and video."
---

# Character Visual Assets

Build reusable stills that keep the character recognizable across shots. Respond in the user's language. Use English for new shared names and files. Preserve established naming in existing archives.

## Choose the scope first

For a template, trial, reset, continuation or full set, follow the [series workflow](references/series.md) ([中文](references/series.zh-CN.md)). Identify the active person and version before selecting any images. Carry only the method across people. A template request ends with one board. A one-shot request ends with one still. A comparison creates alternatives. Track the user's selections per feature. Exclude rejected sources and their descendants on a reset.

For a complete set, expand the chosen design into independent face and standing masters, then produce the relevant views, expressions, styling, poses and scenes. Repair failed panels and identify limited-use shots. Use the [series index](templates/series.csv) and [offline review pack](scripts/review_pack.py) as described in the production guide. Respect narrower instructions, including archive-only requests.

## 1. Select the evidence

- Inspect the actual inputs and the latest explicit selections. Keep approved, provisional, alternate and rejected choices distinct. Resolve a conflict only for the affected feature.
- For a review, give findings and evidence. When asked to produce images, deliver them if the host can render. Otherwise supply the best available references, precise instructions and a list of unrendered views.
- For a simple edit, use the nearest accepted still. For a reusable design, separate the following roles. One image may serve several roles. Request only information that would change the result.

| Role | Preserve | Allow to change |
| --- | --- | --- |
| Face | Two distinctive features, gaze if fixed, hairline and chosen hairstyle | Expression, direction of gaze or hair when requested |
| Body | Version, stance, proportions and silhouette from the closest matching view | Natural perspective, weight shift and fabric effects |
| Outfit | Garment ID, construction, material and recognizable details | Ease, folds and drape for the wearer and pose |

Treat measurements as design targets unless verified. Never infer physical dimensions from pixels. Record a sketch-based interpretation separately from a direct change to an existing image. Check permission and keep unresolved uses pending.

## 2. Create only the requested views

- Select one base per view. Assign every extra image a specific job. Keep the clothing model's face, anatomy and setting out of the transfer. When testing variants, return to each variant's own base. Keep the camera, stance and light comparable.
- Change one main factor at a time. Add a profile when depth matters, or another angle when it resolves a specific uncertainty. Return standalone stills unless a comparison sheet was requested. Use boards for design and sheets for review. Deliver individual frames for reuse.
- See the [production guide](references/production.md) for shot briefs, reusable garment IDs, tests and examples. For a choice, give the IDs, recommendation and deciding difference. Only explicit acceptance confers approval. Continuing does not change status.

## 3. Review the combination

- Report **identity**, **silhouette** and **garment** separately when evaluating a wardrobe or a batch. A correct outfit can still change the figure. Check hands, physical contact, props, light and framing as relevant. Review each person separately in group shots.
- Compare each view against its own source. If requested differences collapse, flag the affected variants even when each still looks plausible. Mark hidden or incomparable details unverified. Use the optional [outline comparison](scripts/compare_silhouette.py) only on aligned views with clear edges, following the production guide.
- Keep the initial result. Correct the largest discrepancy from the nearest usable base, then check the fix and the features meant to stay fixed. Stop when the brief is met. Separate first attempts from revisions, and static evidence from untested motion or lip sync.

## 4. Deliver and protect

- For a small edit, return the image and a short change note. For an archive, preserve originals, use the [basic index](templates/index.csv) or [wardrobe index](templates/wardrobe.csv) and an [editable summary](templates/summary.md). Run the [local archive tool](scripts/asset_pack.py). Check file integrity, visual results and sharing permission independently.
- Keep references, source mappings, working files, prompts and private measurements out of public examples. Review authorized copies for identifying imagery, captions, filenames and metadata. Use a generic text example if a source remains identifiable.

[简体中文指南](references/workflow.zh-CN.md) · [中文制作卡](references/production.zh-CN.md)
