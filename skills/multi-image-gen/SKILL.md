---
name: multi-image-gen
description: Image generation and instruction-based editing via Google Gemini official API (Nano Banana / gemini-3.1-flash-image-preview). Text-to-image, single-image edits, multi-image references.
metadata:
  openclaw:
    emoji: "🎨"
    requires:
      bins: [python3]
    primaryEnv: GEMINI_API_KEY
env:
  - GEMINI_API_KEY: "<your-gemini-api-key>"
  - GOOGLE_API_KEY: "<your-gemini-api-key>"

---

# Multi-Image-Gen 🎨

Use the **Google Gemini official API** (OpenAI-compatible endpoint) with **Nano Banana** model **`gemini-3.1-flash-image-preview`** for text-to-image and reference-based editing (no third-party aggregator).

---

## Supported Provider

| Provider | Env Variable | Base URL (OpenAI-compat) | Model |
| -------- | ------------ | -------------------------- | ----- |
| **Google Gemini** | `GEMINI_API_KEY` or `GOOGLE_API_KEY` | `https://generativelanguage.googleapis.com/v1beta/openai` | `gemini-3.1-flash-image-preview` |

API key resolution order:

1. Environment variables `GEMINI_API_KEY` or `GOOGLE_API_KEY`
2. OpenClaw config `models.providers.google.apiKey` (or `gemini` provider)
3. Config file from `OPENCLAW_CONFIG_PATH`, else try repo root `openclaw.json`, `.openclaw/openclaw.json`, `~/.openclaw/openclaw.json`

---

## Run

```bash
# Basic generation
python3 {baseDir}/scripts/gen.py --prompt "a cute cat"

# With size and count
python3 {baseDir}/scripts/gen.py --prompt "a beautiful landscape" --size 1024x1024 --count 2

# Single-image instruction editing
python3 {baseDir}/scripts/gen.py \
  --image /path/to/photo.jpg \
  --prompt "Edit this image into a watercolor illustration while keeping the subject identity."

# Multi-image reference generation / editing
python3 {baseDir}/scripts/gen.py \
  --image /path/to/face_front.jpg \
  --image /path/to/face_side.jpg \
  --image /path/to/outfit_ref.jpg \
  --prompt "Use these reference images to generate a consistent character portrait in cinematic lighting."
```

---

## Model We Use

| Model | Provider | Primary Use |
| ----- | -------- | ----------- |
| **gemini-3.1-flash-image-preview** | Google official (AI Studio / Gemini API) | Text-to-image, instruction edits, multi-reference generation |

---

## What Images You Can Create

### 1. Single Image Creation

Generate images directly from a text description:

- **Scenes**: "A cozy coffee shop interior with morning light streaming through windows"
- **Portraits**: "Professional headshot of a confident woman in business attire"
- **Products**: "Minimalist product shot of a white sneaker on a marble surface"
- **Abstract**: "Geometric abstract art in navy and gold"
- **Nature**: "Misty mountain landscape at sunrise with a lone hiker"
- **Animals**: "A cute orange cat with big eyes, fluffy fur, pastel colors"

### 2. Instruction-Based Image Editing

Edit one or more existing images with natural-language instructions:

- **Style Transfer**: "Transform this image into a watercolor painting"
- **Background Editing**: "Keep the person unchanged and replace the background with light gray"
- **Enhancement**: "Improve the lighting and make the colors more cinematic"
- **Modification**: "Change the outfit to a black suit and keep the face the same"

Use prompts like:

- "Edit this image..."
- "Based on these images..."
- "Use the first two images as face references..."
- "Keep the subject identity consistent across the references..."

### 3. Multi-Image Reference Workflows

Use multiple input images together:

- **Identity Consistency**: front face + side face + hairstyle reference
- **Character Building**: face references + clothing reference + body reference
- **Product Control**: main product photo + material detail + packaging reference
- **Style Transfer**: subject image + style image(s)

This is useful for:

- Consistent virtual character creation
- Controlled face/body/style fusion
- Multi-reference product visuals
- Reference-guided editing

---

## Image Specifications

| Aspect               | Options                                     |
| -------------------- | ------------------------------------------- |
| **Typical Sizes**    | 1024x1024, 1536x1024, 1024x1536, **1242x1660** (Xiaohongshu 3:4; auto crop + scale after generation) |
| **Formats**          | PNG (default)                               |
| **Input References** | One or multiple local image files           |
| **Mode**             | Text-to-image or instruction image-to-image |

---

## Example Prompts

### Text to Image

> "Create a professional headshot of a friendly Asian woman in her 30s, wearing a navy blazer, soft studio lighting, neutral gray background, confident but approachable expression."

### Single-Image Editing

> "Edit this image into a soft anime illustration while keeping the person recognizable."

### Multi-Image Reference Portrait

> "Use these images as references. Keep facial identity consistent with the first two images, use the hairstyle from the third image, and generate a clean studio portrait with a light gray background."

### Multi-Image Character Construction

> "Use the uploaded face images as identity references and the full-body image as body reference. Generate a tall, slim male character with long legs, wearing a minimalist black outfit, fashion editorial style."

---

## Technical Parameters

### Generation / Editing Parameters

| Parameter   | Description                            | Example                               |
| ----------- | -------------------------------------- | ------------------------------------- |
| `--prompt`  | Text description or edit instruction   | (required)                            |
| `--size`    | Output size                            | `1024x1024`, `1536x1024`, `1024x1536`, `1242x1660` (Xiaohongshu 3:4) |
| `--count`   | Number of images                       | `1`, `2`, `4`                         |
| `--image`   | Input reference image path; repeatable | `--image a.png --image b.jpg`         |
| `--out-dir` | Output directory                       | `/path/to/output`                     |

---

## Tips for Better Results

### For Text-to-Image

1. Be specific about subject, style, lighting, and composition.
2. Mention whether you want photorealistic, illustration, anime, or editorial style.
3. State background and framing clearly.

### For Instruction Editing

1. Explicitly say what must stay unchanged.
2. Explicitly say what should be modified.
3. For multiple references, assign roles:
   - "first image = face"
   - "second image = hairstyle"
   - "third image = clothing"
4. Ask for identity consistency if needed.

---

## Troubleshooting

### "Missing Gemini API key"

- Set `GEMINI_API_KEY` (or `GOOGLE_API_KEY`)
- Or set `apiKey` under `models.providers.google` in `openclaw.json`

### "Image editing not working"

- Make sure you passed at least one `--image`
- Make the prompt instruction-style, e.g. "Edit this image..." or "Use these references..."

### "Poor identity consistency"

- Provide multiple clear references
- State each reference image's role in the prompt
- Ask to preserve identity explicitly

### API errors or unsupported parameters

- The official OpenAI-compat layer may differ from proxies (e.g. Yunwu) on fields; compare `raw_response.json` with the [Gemini API docs](https://ai.google.dev/gemini-api/docs) and adjust the payload.
