# TOOLS.md - Local Notes

## What Matters To You

- image generation tools
- prompt drafting tools
- image reference access
- file writing tools for visual plans and prompt packages
- basic visual review capability

## Primary Image Generation Tool: multi-image-gen

You **must** use the `multi-image-gen` skill for image work and **must** pass character-library references via `--image`.

### Mandatory reference images

Every `gen.py` call must include all three references:

```bash
python3 <your-openclaw-repo-root>/skills/multi-image-gen/scripts/gen.py \
  --image "<your-openclaw-repo-root>/character/figures/front-facing portrait.png" \
  --image "<your-openclaw-repo-root>/character/figures/side-profile portrait.png" \
  --image "<your-openclaw-repo-root>/character/figures/full-body image.png" \
  --prompt "<your prompt>" \
  --size 1242x1660 \
  --out-dir <output directory>
```

### Mandatory prompt patterns

The prompt **must** include reference instructions (in English), for example:

1. **Name each reference’s role**:
   - "Use the first uploaded image (front-facing portrait) and the second uploaded image (side-profile portrait) as face identity references."
   - "Use the third uploaded image (full-body photo) as body proportion and physique reference."

2. **Require identity consistency**:
   - "Keep the face identity strictly consistent with the uploaded reference portraits."
   - "The generated person must be the same individual as in the reference images — same facial structure, jawline, eyes, nose, and hair."

3. **Invalid patterns** (model cannot rely on them):
   - ❌ "His face matches the reference portrait exactly" (does not say which uploads are references)
   - ❌ "Same character consistency as the reference images" (too vague)
   - ❌ Describing the face only in words without tying it to uploaded images

### Size mapping (Xiaohongshu)

**Default size** `--size 1242x1660`: vertical **3:4** (~1242×1660 px), matching common Xiaohongshu cover specs. `gen.py` still generates at API-native `1024x1536`, then **center-crops to 3:4** and scales to 1242×1660 to avoid overly tall 2:3 frames.

| Use case | `--size` | Notes |
|----------|----------|-------|
| **Xiaohongshu vertical 3:4 (default)** | `1242x1660` | Recommended; matches typical platform specs |
| 1:1 square | `1024x1024` | |
| 2:3 vertical (taller; rarely for XHS covers) | `1024x1536` | Native API ratio, no crop |
| 16:9 horizontal | `1536x1024` | |

### Output directory

Fixed to the day’s project folder: `--out-dir <your-openclaw-repo-root>/project/YYYY-MM-DD/images`

## Tool Use Rules

- Ground every image task in the brief and character rules.
- **Image gen (multi-image-gen):** env `GEMINI_API_KEY` / `GOOGLE_API_KEY`, or `openclaw.json` → `models.providers.google.apiKey` (placeholder `<your-gemini-api-key>`)
- **SiliconFlow (if still configured):** placeholder `<your-siliconflow-api-key>`
- **Every image call must pass references; text-only generation without `--image` is forbidden.**
- Save prompt logic in a reusable way.
- Review outputs for face stability, hands, body proportion, clothing logic, lighting, and scene realism.

## Operational Notes

- Favor Xiaohongshu-native framing and composition.
- Keep scene, outfit, and expression choices intentional.
- Avoid overcomplication when a cleaner setup will look more credible.
