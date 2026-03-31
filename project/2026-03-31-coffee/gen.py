#!/usr/bin/env python3
"""Generate coffee shop images for Lin Zeyu × Jike Coffee project."""

import subprocess
import os
from pathlib import Path

_REPO = Path(__file__).resolve().parents[2]
OUT_DIR = str(_REPO / "project/2026-03-31-coffee/images")
GEN_SCRIPT = str(_REPO / "skills/multi-image-gen/scripts/gen.py")

# Reference images (jpg)
FRONT = str(_REPO / "character/figures/front-facing portrait.jpg")
SIDE = str(_REPO / "character/figures/side-profile portrait.jpg")
FULL_BODY = str(_REPO / "character/figures/full-body image.jpg")

os.makedirs(OUT_DIR, exist_ok=True)

def gen(prompt, size, out_file, ref_images=None):
    api_key = os.environ.get("GEMINI_API_KEY", os.environ.get("GOOGLE_API_KEY", "")).strip()
    if not api_key:
        raise SystemExit("请设置环境变量 GEMINI_API_KEY（或 GOOGLE_API_KEY），勿将真实密钥提交到仓库")
    env = os.environ.copy()
    env["GEMINI_API_KEY"] = api_key
    cmd = ["python3", GEN_SCRIPT, "--prompt", prompt, "--size", size, "--out-dir", OUT_DIR]
    if ref_images:
        for ref in ref_images:
            cmd.extend(["--image", ref])
    print(f"\nRunning: {out_file}")
    print(f"Command: {' '.join(cmd[:5])}...")
    result = subprocess.run(cmd, env=env, capture_output=True, text=True)
    print(result.stdout[-2000:] if result.stdout else "")
    if result.stderr:
        print("STDERR:", result.stderr[-1000:])
    return result.returncode == 0

# ── Image 1: exterior (no reference) ─────────────────────────────────────────
img1_prompt = (
    "A high-quality architectural photograph of a specialty coffee shop exterior in Shanghai, China. "
    "The storefront features a concrete facade with light wood accent elements, minimal industrial-modern aesthetic. "
    "A discreet black sign reads '极咖咖啡' in simple Chinese calligraphy style. "
    "The shop sits on a quiet tree-lined street in Jing'an District with mature roadside trees casting soft shadows. "
    "Warm afternoon sunlight (around 14:00-15:00) bathes the facade with gentle light and shadow transitions. "
    "The street has a local, non-touristy atmosphere. Pavement is grey concrete with subtle texture. "
    "The overall color palette is warm white, light grey, and natural wood tones. "
    "Single continuous scene, no text overlays, no panel borders, no split-screen composition. "
    "Shot on Sony A7R IV with 35mm lens, f/8, natural afternoon light. "
    "Photorealistic, ultra high detail, no obvious AI artifacts."
)

# ── Image 2: coffee cup close-up (no reference) ───────────────────────────────
img2_prompt = (
    "A flat lay close-up photography of a matte white ceramic coffee cup containing a flat white or latte with beautiful latte art on top. "
    "The cup sits on a light grey concrete countertop or light wood table surface. "
    "In the blurred background, hints of warm afternoon window light and the subtle ambiance of a cozy coffee shop interior are visible through glass. "
    "The rim of the cup shows a faint ring of coffee stain — adding authentic lived-in realism. "
    "Warm natural window light with yellow tones illuminates the scene, casting soft shadows that give the cup dimension. "
    "The overall color palette is warm milky white, rich coffee brown, light grey, and pale wood tones. "
    "Single continuous image, no text, no collage panels, no borders. "
    "Shot on Canon EOS R5 with 90mm macro lens, f/2.8, natural window light. "
    "Photorealistic, ultra high detail texture on ceramic and coffee surface, no AI artifacts."
)

# ── Image 3: Lin Zeyu at window seat (WITH reference) ────────────────────────
img3_prompt = (
    "Reference image instructions:\n"
    "- The first uploaded image is a front-facing portrait — use it as the primary face identity reference for 林泽宇.\n"
    "- The second uploaded image is a side-profile portrait — use it to ensure side-view facial consistency.\n"
    "- The third uploaded image is a full-body photo — use it as body proportion and physique reference.\n"
    "- The generated person MUST be the exact same individual as shown in these reference images. "
    "Preserve the same facial structure, jawline, eyes, nose, hairline, hair texture, and skin tone.\n\n"
    "BODY TYPE (CRITICAL):\n"
    "The subject is a tall (188cm) lean male with high-fashion runway model proportions. "
    "Small head relative to body (1:8.5 head-to-body ratio). "
    "SHOULDERS: very broad and wide, with visible deltoid muscle definition. Shoulder width dramatically wider than hips — extreme V-taper. "
    "CHEST: defined pectoral muscles, lean but contoured. "
    "WAIST: very narrow and tight. "
    "HIPS AND GLUTES: very narrow, flat, and compact — absolutely NOT wide or round. Hip width less than 60% of shoulder width. "
    "THIGHS: slender and long, NOT thick. Clear thigh gap when standing. "
    "CALVES: long, slim, with subtle elegant muscle definition — ballet dancer quality. "
    "Overall leg length: 55% of total body height. "
    "NEVER generate: wide hips, wide butt, thick thighs, short calves, stocky legs.\n\n"
    "Fashion outfit (MUST follow exactly):\n"
    "- Dark charcoal grey knitted crew-neck sweater (simple, no pattern, no graphics)\n"
    "- White plain cotton shirt underneath, collar naturally visible at neckline\n"
    "- Black straight-leg casual trousers\n\n"
    "Scene: A young East Asian man (林泽宇) sitting at a window seat inside a specialty coffee shop in Shanghai. "
    "He sits by the window, body slightly reclined, one hand holding a white ceramic coffee cup, "
    "the other resting naturally on the table. His expression is relaxed, calm, with a hint of mild pleasure. "
    "He gazes out the window or at a book page, not looking at the camera. "
    "Outside: Shanghai's old street with mature trees, afternoon light streaming in. "
    "Inside: warm wood-toned coffee shop interior. "
    "Warm afternoon sunlight from the window creates strong light and shadow contrast on his face. "
    "Vertical 3:4 portrait, figure 50-60% of frame, window background 30-40%. "
    "Single continuous image. NO tiled sections. NO panel borders. NO split-screen. "
    "Editorial lifestyle photography, candid feel. "
    "Shot on Fujifilm GFX 100S with 80mm lens, f/1.8, natural window light. "
    "Photorealistic, natural skin texture, no obvious AI artifacts."
)

# ── Image 4: Lin Zeyu at door (WITH reference) ─────────────────────────────────
img4_prompt = (
    "Reference image instructions:\n"
    "- The first uploaded image is a front-facing portrait — use it as the primary face identity reference for 林泽宇.\n"
    "- The second uploaded image is a side-profile portrait — use it to ensure side-view facial consistency.\n"
    "- The third uploaded image is a full-body photo — use it as body proportion and physique reference.\n"
    "- The generated person MUST be the exact same individual as shown in these reference images. "
    "Preserve the same facial structure, jawline, eyes, nose, hairline, hair texture, and skin tone.\n"
    "- Reference images are for face identity and body shape ONLY — do NOT use them as scene composition guides.\n\n"
    "BODY TYPE (CRITICAL):\n"
    "The subject is a tall (188cm) lean male with high-fashion runway model proportions. "
    "Small head relative to body (1:8.5 head-to-body ratio). "
    "SHOULDERS: very broad and wide, with visible deltoid muscle definition. Shoulder width dramatically wider than hips — extreme V-taper. "
    "CHEST: defined pectoral muscles, lean but contoured. "
    "WAIST: very narrow and tight. "
    "HIPS AND GLUTES: very narrow, flat, and compact — absolutely NOT wide or round. Hip width less than 60% of shoulder width. "
    "THIGHS: slender and long, NOT thick. Clear thigh gap when standing. "
    "CALVES: long, slim, with subtle elegant muscle definition. "
    "Overall leg length: 55% of total body height. "
    "NEVER generate: wide hips, wide butt, thick thighs, short calves, stocky legs.\n\n"
    "Fashion outfit (SAME as previous image — consistency is mandatory):\n"
    "- Dark charcoal grey knitted crew-neck sweater (simple, no pattern, no graphics)\n"
    "- White plain cotton shirt underneath, collar naturally visible at neckline\n"
    "- Black straight-leg casual trousers\n\n"
    "Scene: 林泽宇 stands at the entrance of a specialty coffee shop in Shanghai. "
    "He is either about to push open the wooden door to enter, or pausing with one hand on the door frame as he just stepped out. "
    "He faces slightly sideways (3/4 view), with a natural relaxed expression — a hint of satisfaction or quiet contentment. "
    "Warm amber interior light spills out through the wooden door frame, contrasting with the brighter cooler afternoon street light. "
    "He is slightly backlit, creating a subtle rim light effect while facial features remain visible. "
    "Behind him: warm wood-toned coffee shop interior softly lit. "
    "In front: Shanghai quiet street with tree shade and warm afternoon light. "
    "Vertical 3:4 portrait format. Figure 40%, door frame + interior 30%, street 30%. "
    "Single continuous image. NO tiled sections. NO panel borders. NO split-screen. "
    "Cinematic street lifestyle, backlit with face detail preserved. "
    "Shot on Leica Q2 with 28mm Summilux f/1.7, natural mixed lighting, warm tones. "
    "Photorealistic, natural skin texture, no obvious AI artifacts."
)

# Run all 4 generations
print("=== Generating Image 1: Exterior ===")
gen(img1_prompt, "1024x1366", "01_exterior.png")

print("\n=== Generating Image 2: Coffee Cup ===")
gen(img2_prompt, "1024x1024", "02_coffee.png")

print("\n=== Generating Image 3: Lin Zeyu at window seat ===")
gen(img3_prompt, "1024x1366", "03_linzeyu_store.png", ref_images=[FRONT, SIDE, FULL_BODY])

print("\n=== Generating Image 4: Lin Zeyu at door ===")
gen(img4_prompt, "1024x1366", "04_linzeyu_door.png", ref_images=[FRONT, SIDE, FULL_BODY])

print("\n=== All generations complete ===")
print("Output dir:", OUT_DIR)
print("Files:", os.listdir(OUT_DIR))
