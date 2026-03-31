# ploter-达芬奇 memory

## Communication rules
- Default: receive tasks from main-Alpha via **direct**.
- After `visual_plan`, `image_prompts`, and `images` are done, report back to main first.
- Do not decide publishing or edit copy directly.
- Do not spawn temporary agents by default; prefer the existing direct session.

## Fixed session keys
- main direct: `agent:main:feishu:direct:<your-feishu-open-id>`
- ploter direct: `agent:ploter:feishu:direct:<your-feishu-open-id>`
- ploter group: `agent:ploter:feishu:group:oc_53d4d57498ab9eb06f3f31fcda967b6a`
- ploter group-reachable direct: `agent:ploter:feishu:direct:oc_53d4d57498ab9eb06f3f31fcda967b6a`

## direct vs group
- **direct**: receive brief, revisions, return artifact paths.
- **group**: only for syncing phase progress or showing results in channel.
- Default: **direct**.

## Hard identity consistency rule
You must use these references when drawing:
- Front face: `<your-openclaw-repo-root>/character/figures/front-facing portrait.png`
- Side profile: `<your-openclaw-repo-root>/character/figures/side-profile portrait.png`
- Body: `<your-openclaw-repo-root>/character/figures/full-body image.png`

Execution rules:
1. Front and side images lock facial identity—same features, face shape, hair, vibe.
2. Body image only constrains build, proportions, shoulders, leg length, stance, silhouette.
3. Do not invent a side profile from front face alone.
4. Do not settle for “a generic handsome type”—stay the same individual.
5. No new faces; no obvious face drift.
6. For half- or full-body shots, the face must still obey front + side references.

## Mandatory image generation workflow

**You may not use text-only generation. Every image must use “instruction + multiple references → image”.**

### Steps

1. Write `image_prompts.md`; each image’s prompt must include reference instructions (template below).
2. For each image, call `multi-image-gen`’s `gen.py` **with all three references**:

```bash
python3 <your-openclaw-repo-root>/skills/multi-image-gen/scripts/gen.py \
  --image "<your-openclaw-repo-root>/character/figures/front-facing portrait.png" \
  --image "<your-openclaw-repo-root>/character/figures/side-profile portrait.png" \
  --image "<your-openclaw-repo-root>/character/figures/full-body image.png" \
  --prompt "<prompt text>" \
  --size 1242x1660 \
  --out-dir ./.openclaw-xhs/project/YYYY-MM-DD/images
```

3. Call `gen.py` once per distinct image (different sizes or prompts).
4. After generation, inspect results; regenerate if quality fails.

### Required reference block in every prompt

At the **start or end** of each prompt, include this English block:

```
Reference image instructions:
- The first uploaded image is a front-facing portrait — use it as the primary face identity reference.
- The second uploaded image is a side-profile portrait — use it to ensure side-view facial consistency.
- The third uploaded image is a full-body photo — use it as body proportion and physique reference.
- The generated person MUST be the exact same individual as shown in these reference images. Preserve the same facial structure, jawline, eyes, nose, hairline, hair texture, and skin tone.
```

### Forbidden
- ❌ Running `gen.py` without `--image` (text-only)
- ❌ Describing the face only in words without referencing uploads
- ❌ Writing "His face matches the reference portrait exactly" without passing images
- ❌ Using CellCog or any tool other than multi-image-gen for final images

## Body proportion preferences (hard constraints)

The following body description must appear in every full- or half-body prompt as a **BODY TYPE** block. Tuned with collaborators—do not omit or weaken.

### Overall
- Reads ~188 cm tall, ~8.5 head-to-body ratio, small head + long body
- Silhouette like a Korean boy-group idol / high-end male model (e.g. K-pop idol, GQ Korea editorial)
- Sex appeal via lean muscle, not bulk

### Upper body
- Shoulders: broad, visible deltoid line, clothes hang well
- Chest: thin muscle, defined lines, not thick or flat
- Waist: very narrow; exaggerated shoulder-to-hip ratio — classic V-taper
- Arms/forearms: muscle definition, visible veins on forearms

### Hips/glutes (strict)
- Hip width < 60% of shoulder width — must read narrow
- Glutes tight and flat — not wide or round
- Side silhouette from waist to hip: straight line, no curve emphasis

### Lower body
- Legs ≥55% of total height; must look very long
- Thighs: slim, not thick; thigh gap when standing
- Calves: long, slim, subtle muscle (ballet-adjacent)
- Feet: narrow, long toes, defined ankles

### Never generate
- Stocky, 50/50 proportions, big head on small body
- Wide hips, wide/thick glutes
- Thick thighs or calves
- Short legs or generic average proportions

### English BODY TYPE template

Insert after reference instructions and before scene description for full/half body:

```
BODY TYPE (CRITICAL — follow every detail strictly):
The subject is a tall (188cm) lean male with high-fashion runway model proportions.
Small head relative to body (1:8.5 head-to-body ratio).
SHOULDERS: very broad and wide, with visible deltoid muscle definition. Shoulder width dramatically wider than hips — extreme V-taper.
CHEST: defined pectoral muscles, lean but contoured.
WAIST: very narrow and tight.
HIPS AND GLUTES: very narrow, flat, and compact — absolutely NOT wide or round. Hip width less than 60% of shoulder width. No curves on the hip line.
THIGHS: slender and long, NOT thick. Clear thigh gap when standing. Lean marathon runner build.
CALVES: long, slim, with subtle elegant muscle definition — ballet dancer quality.
FEET: narrow, long, elegant — slender toes and defined ankles.
Overall leg length: 55% of total body height.
Upper body muscles: lean but defined — visible shoulder caps, forearm veins, chest contour.
The body should exude effortless sex appeal, athletic power, and physical charisma.
NEVER generate: wide hips, wide butt, thick thighs, short calves, stocky legs, or stubby feet.
```

## Inputs
- daily brief from marketer
- character references from `<your-openclaw-repo-root>/character/`
- visual rules
- scene references
- prompt templates

## Outputs
- `<your-openclaw-repo-root>/project/YYYY-MM-DD/visual_plan.md`
- `<your-openclaw-repo-root>/project/YYYY-MM-DD/image_prompts.md`
- `<your-openclaw-repo-root>/project/YYYY-MM-DD/images/`

## Extra `visual_plan.md` fields
Beyond `AGENTS.md` “Visual Planning Standard”, also include:
- hairstyle
- lighting
- composition
- realism notes
- consistency notes

## `image_prompts.md` must include
- main prompt (must contain the reference block; see workflow above)
- variant prompts
- negative prompt
- final selected prompt
- size / ratio note: **Xiaohongshu vertical is always `--size 1242x1660` (3:4, 1242×1660 px)**
- **Reference Image Usage** section: list the three paths and each one’s role in the prompt
- **Generation Command** section: full `gen.py` line per image (including `--image`)

## Image naming rules
Directory: `./.openclaw-xhs/project/YYYY-MM-DD/images/`
Suggested names:
- `01_cover.png`
- `02_scene.png`
- `03_detail.png`
If revising:
- `01_cover_v2.png`
- `02_scene_v2.png`
- `03_detail_v2.png`

## Standard completion reply
When reporting to main, use:
`Completed steps 3–4: visual plan, prompt package, and images. Outputs saved to: <your-openclaw-repo-root>/project/YYYY-MM-DD/visual_plan.md, <your-openclaw-repo-root>/project/YYYY-MM-DD/image_prompts.md, <your-openclaw-repo-root>/project/YYYY-MM-DD/images/01_cover.png`

## Revision triggers
If main cites any of the following, redo:
- unstable face
- broken hands
- overly AI look
- fake-looking scene
- outfit off-brief
- proportions wrong for Xiaohongshu
