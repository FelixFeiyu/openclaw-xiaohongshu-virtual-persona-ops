#!/usr/bin/env python3
"""Image generation via Google Gemini official API (OpenAI-compatible), Nano Banana / gemini-3.1-flash-image-preview."""
import argparse
import base64
import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.request
from html import escape as html_escape
from pathlib import Path


# Google AI Studio / Gemini API — OpenAI-compatible endpoint (not third-party proxies)
BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai"
API_KEY_ENVS = ("GEMINI_API_KEY", "GOOGLE_API_KEY")
MODEL = "gemini-3.1-flash-image-preview"
VALID_SIZES = ["1024x1024", "1536x1024", "1024x1536", "1242x1660"]

# Xiaohongshu vertical 3:4 target pixels; API often generates 1024x1536 (2:3) then center-crop + scale
XHS_VERTICAL_3_4 = "1242x1660"
XHS_TARGET_W, XHS_TARGET_H = 1242, 1660
API_SIZE_FOR_XHS_3_4 = "1024x1536"


def slugify(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    text = re.sub(r"-{2,}", "-", text).strip("-")
    return text or "image"


def default_out_dir() -> Path:
    now = dt.datetime.now().strftime("%Y-%m-%d-%H-%M-%S")
    base = Path("./tmp")
    base.mkdir(parents=True, exist_ok=True)
    return base / f"multi-image-gen-{now}"


def _config_candidates() -> list[str]:
    paths: list[str] = []
    env_path = os.environ.get("OPENCLAW_CONFIG_PATH", "").strip()
    if env_path:
        paths.append(os.path.expanduser(env_path))
    repo_root = Path(__file__).resolve().parents[3]
    for cand in (repo_root / "openclaw.json", repo_root / ".openclaw" / "openclaw.json"):
        if cand.is_file():
            paths.append(str(cand))
    home_cfg = os.path.expanduser("~/.openclaw/openclaw.json")
    if home_cfg not in paths:
        paths.append(home_cfg)
    return paths


def get_api_key(config_path: str | None = None) -> str:
    """Gemini API key: env GEMINI_API_KEY / GOOGLE_API_KEY, or OpenClaw models.providers.google.apiKey."""
    for name in API_KEY_ENVS:
        v = os.environ.get(name, "").strip()
        if v:
            return v

    candidates = [config_path] if config_path else _config_candidates()
    for path in candidates:
        if not path or not os.path.exists(path):
            continue
        try:
            with open(path, encoding="utf-8") as f:
                config = json.load(f)
            providers = config.get("models", {}).get("providers", {})
            google = providers.get("google") or providers.get("gemini")
            if isinstance(google, dict) and google.get("apiKey"):
                return str(google["apiKey"]).strip()
        except Exception:
            pass

    return ""


def normalize_image_args(image_args: list[str] | None) -> list[str]:
    """Support repeated --image flags and comma-separated values."""
    if not image_args:
        return []
    paths: list[str] = []
    for item in image_args:
        for part in item.split(","):
            part = part.strip()
            if part:
                paths.append(part)
    return paths


KNOWN_IMAGE_MIMES = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".gif": "image/gif",
    ".webp": "image/webp",
    ".bmp": "image/bmp",
}


def file_to_data_url(path: str) -> str:
    file_path = Path(path).expanduser()
    if not file_path.exists():
        raise FileNotFoundError(f"Image not found: {file_path}")

    raw = file_path.read_bytes()
    suffix = file_path.suffix.lower()
    mime = KNOWN_IMAGE_MIMES.get(suffix, "application/octet-stream")
    encoded = base64.b64encode(raw).decode("utf-8")
    return f"data:{mime};base64,{encoded}"


def build_multimodal_content(prompt: str, image_paths: list[str]) -> list[dict]:
    content = [{"type": "text", "text": prompt}]
    for path in image_paths:
        content.append(
            {
                "type": "image_url",
                "image_url": {
                    "url": file_to_data_url(path)
                },
            }
        )
    return content


def post_json(url: str, api_key: str, payload: dict, timeout: int = 300) -> dict:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        method="POST",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        data=body,
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        payload_text = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"API failed ({e.code}): {payload_text}") from e


def generate_images(api_key: str, prompt: str, size: str, count: int, image_paths: list[str]) -> dict:
    """
    Generate images via Gemini official OpenAI-compatible chat/completions.

    Multimodal user message; response parsing supports common Gemini / OpenAI shapes.
    """
    url = f"{BASE_URL}/chat/completions"
    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "user",
                "content": build_multimodal_content(prompt, image_paths),
            }
        ],
        "modalities": ["text", "image"],
        "size": size,
        "n": count,
    }
    return post_json(url, api_key, payload)


def _collect_candidate_images(obj, out: list[dict]) -> None:
    """Recursively collect image-like payloads from several common response shapes."""
    if isinstance(obj, dict):
        if any(k in obj for k in ("b64_json", "image_base64", "base64", "url")):
            out.append(obj)

        # Common multimodal content shapes
        typ = obj.get("type")
        if typ in {"image", "output_image", "image_url"}:
            out.append(obj)

        for value in obj.values():
            _collect_candidate_images(value, out)
    elif isinstance(obj, list):
        for item in obj:
            _collect_candidate_images(item, out)


def extract_images(response: dict) -> list[dict]:
    """Extract output images from varied API response shapes."""
    found: list[dict] = []
    _collect_candidate_images(response, found)

    # Also handle plain-string message.content with markdown data-URL images
    # (e.g. gemini-3.1-flash-image-preview returns "![image](data:image/jpeg;base64,...)")
    for choice in response.get("choices", []):
        msg = choice.get("message", {})
        content = msg.get("content", "")
        if isinstance(content, str):
            for m in re.finditer(r"!\[.*?\]\((data:image/(\w+);base64,([^)]+))\)", content):
                data_url, full_b64 = m.group(1), m.group(3)
                mime = f"image/{m.group(2)}"
                found.append({
                    "image_url": {"url": f"data:{mime};base64,{full_b64}"}
                })

    deduped: list[dict] = []
    seen: set[str] = set()
    for item in found:
        key = json.dumps(item, sort_keys=True, ensure_ascii=False)
        if key not in seen:
            seen.add(key)
            deduped.append(item)
    return deduped


def download_and_save(url: str, filepath: Path) -> None:
    try:
        urllib.request.urlretrieve(url, filepath)
    except urllib.error.URLError as e:
        raise RuntimeError(f"Failed to download image from {url}: {e}") from e


def finalize_xhs_vertical_3_4(filepath: Path, target_w: int, target_h: int) -> None:
    """Center-crop to 3:4 then resize to Xiaohongshu-style portrait (e.g. 1242x1660)."""
    try:
        from PIL import Image
    except ImportError as e:
        raise RuntimeError(
            "Pillow is required for --size 1242x1660 (post-crop/resize). Install: pip install Pillow"
        ) from e

    target_aspect = target_w / target_h
    resample = Image.Resampling.LANCZOS if hasattr(Image, "Resampling") else Image.LANCZOS

    with Image.open(filepath) as img:
        if img.mode not in ("RGB", "RGBA"):
            img = img.convert("RGBA")
        w, h = img.size
        cur = w / h
        if cur > target_aspect:
            new_w = max(1, int(round(h * target_aspect)))
            left = (w - new_w) // 2
            img = img.crop((left, 0, left + new_w, h))
        elif cur < target_aspect:
            new_h = max(1, int(round(w / target_aspect)))
            top = (h - new_h) // 2
            img = img.crop((0, top, w, top + new_h))
        img = img.resize((target_w, target_h), resample)
        img.save(filepath, format="PNG", optimize=True)


def save_image_item(img_data: dict, filepath: Path) -> bool:
    """Save one image item from any supported response shape."""
    if img_data.get("b64_json"):
        filepath.write_bytes(base64.b64decode(img_data["b64_json"]))
        return True

    if img_data.get("image_base64"):
        filepath.write_bytes(base64.b64decode(img_data["image_base64"]))
        return True

    if img_data.get("base64"):
        filepath.write_bytes(base64.b64decode(img_data["base64"]))
        return True

    if img_data.get("url"):
        download_and_save(img_data["url"], filepath)
        return True

    image_url = img_data.get("image_url")
    if isinstance(image_url, dict) and image_url.get("url"):
        url = image_url["url"]
        if url.startswith("data:") and "," in url:
            _, b64 = url.split(",", 1)
            filepath.write_bytes(base64.b64decode(b64))
        else:
            download_and_save(url, filepath)
        return True

    return False


def write_gallery(out_dir: Path, items: list[dict]) -> None:
    thumbs = "\n".join(
        [
            f"""
<figure>
  <a href="{html_escape(it["file"], quote=True)}"><img src="{html_escape(it["file"], quote=True)}" loading="lazy" /></a>
  <figcaption>{html_escape(it["prompt"])}</figcaption>
</figure>
""".strip()
            for it in items
        ]
    )
    html = f"""<!doctype html>
<meta charset="utf-8" />
<title>multi-image-gen</title>
<style>
  :root {{ color-scheme: dark; }}
  body {{ margin: 24px; font: 14px/1.4 ui-sans-serif, system-ui; background: #0b0f14; color: #e8edf2; }}
  h1 {{ font-size: 18px; margin: 0 0 16px; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 16px; }}
  figure {{ margin: 0; padding: 12px; border: 1px solid #1e2a36; border-radius: 14px; background: #0f1620; }}
  img {{ width: 100%; height: auto; border-radius: 10px; display: block; }}
  figcaption {{ margin-top: 10px; color: #b7c2cc; }}
  code {{ color: #9cd1ff; }}
</style>
<h1>multi-image-gen</h1>
<p>Output: <code>{html_escape(out_dir.as_posix())}</code></p>
<div class="grid">
{thumbs}
</div>
"""
    (out_dir / "index.html").write_text(html, encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Generate or edit images via Google Gemini (Nano Banana / gemini-3.1-flash-image-preview)."
    )
    ap.add_argument("--prompt", required=True, help="Text prompt or editing instruction")
    ap.add_argument(
        "--size",
        default="1024x1024",
        help=(
            "Output size. Use 1242x1660 for Xiaohongshu vertical 3:4 "
            "(API uses 1024x1536 then center-crop + resize)."
        ),
    )
    ap.add_argument("--count", type=int, default=1, help="Number of output images")
    ap.add_argument(
        "--image",
        action="append",
        default=[],
        help="Input image path. Repeat this flag for multiple images, or pass comma-separated paths.",
    )
    ap.add_argument("--out-dir", default="", help="Output directory")
    args = ap.parse_args()

    api_key = get_api_key()
    if not api_key:
        print("Missing Gemini API key", file=sys.stderr)
        print(f"Set {' or '.join(API_KEY_ENVS)} or models.providers.google.apiKey in openclaw.json", file=sys.stderr)
        return 2

    if args.size not in VALID_SIZES:
        print(f"Invalid size: {args.size}", file=sys.stderr)
        print(f"Available sizes: {', '.join(VALID_SIZES)}", file=sys.stderr)
        return 2

    requested_size = args.size
    api_size = API_SIZE_FOR_XHS_3_4 if requested_size == XHS_VERTICAL_3_4 else requested_size

    image_paths = normalize_image_args(args.image)
    out_dir = Path(args.out_dir).expanduser() if args.out_dir else default_out_dir()
    out_dir.mkdir(parents=True, exist_ok=True)

    mode = "instruction image editing / reference generation" if image_paths else "text-to-image"
    print(f"[gemini] Mode: {mode}")
    print(f"Model: {MODEL}")
    print(f"Prompt: {args.prompt}")
    print(f"Size: {requested_size}" + (f" (API: {api_size})" if api_size != requested_size else ""))
    print(f"Count: {args.count}")
    if image_paths:
        print(f"Input images ({len(image_paths)}):")
        for p in image_paths:
            print(f"  - {p}")

    try:
        response = generate_images(
            api_key=api_key,
            prompt=args.prompt,
            size=api_size,
            count=args.count,
            image_paths=image_paths,
        )
    except (RuntimeError, FileNotFoundError) as e:
        print(str(e), file=sys.stderr)
        return 1

    image_items = extract_images(response)
    if not image_items:
        (out_dir / "raw_response.json").write_text(
            json.dumps(response, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        print("No output images found in API response.", file=sys.stderr)
        print(f"Saved raw response to: {(out_dir / 'raw_response.json').as_posix()}", file=sys.stderr)
        return 1

    saved_items: list[dict] = []
    for idx, img_data in enumerate(image_items[: args.count], start=1):
        filename = f"{idx:03d}-{slugify(args.prompt)[:40]}.png"
        filepath = out_dir / filename
        if save_image_item(img_data, filepath):
            if requested_size == XHS_VERTICAL_3_4:
                try:
                    finalize_xhs_vertical_3_4(filepath, XHS_TARGET_W, XHS_TARGET_H)
                except RuntimeError as e:
                    print(str(e), file=sys.stderr)
                    return 1
            saved_items.append({"prompt": args.prompt, "file": filename})
            print(f"Saved: {filename}")

    if not saved_items:
        print("Images were detected in the response but could not be saved.", file=sys.stderr)
        return 1

    (out_dir / "prompts.json").write_text(
        json.dumps(
            {
                "model": MODEL,
                "prompt": args.prompt,
                "size": requested_size,
                "api_size": api_size,
                "count": args.count,
                "input_images": image_paths,
                "outputs": saved_items,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    write_gallery(out_dir, saved_items)
    print(f"\nGallery: {(out_dir / 'index.html').as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
