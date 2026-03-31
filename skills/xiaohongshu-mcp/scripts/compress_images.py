#!/usr/bin/env python3
"""
Compress images for Xiaohongshu publishing.

The xiaohongshu-mcp server has a race condition where it clicks the Publish button
before large images finish uploading server-side. Compressing images to <200KB
ensures the upload completes before the button click.

Usage:
    python compress_images.py <input_dir> [output_dir] [--quality 85] [--max-width 1080]
    python compress_images.py image1.png image2.png [--output-dir ./compressed]

Examples:
    python compress_images.py ./images ./images_compressed
    python compress_images.py photo.png --quality 80 --max-width 1440
"""

import argparse
import os
import sys

try:
    from PIL import Image
except ImportError:
    print("Error: Pillow not installed. Run: pip install Pillow (or: sudo apt install python3-pil)")
    sys.exit(1)


def compress_image(src_path, dst_path, quality=85, max_width=1080):
    img = Image.open(src_path).convert("RGB")

    w, h = img.size
    if w > max_width:
        ratio = max_width / w
        img = img.resize((max_width, int(h * ratio)), Image.LANCZOS)

    img.save(dst_path, "JPEG", quality=quality, optimize=True)

    src_kb = os.path.getsize(src_path) / 1024
    dst_kb = os.path.getsize(dst_path) / 1024
    ratio_pct = (1 - dst_kb / src_kb) * 100 if src_kb > 0 else 0
    print(f"  {os.path.basename(src_path)}: {src_kb:.0f}KB -> {dst_kb:.0f}KB ({ratio_pct:.0f}% smaller)")
    return dst_path


def main():
    parser = argparse.ArgumentParser(description="Compress images for Xiaohongshu publishing")
    parser.add_argument("inputs", nargs="+", help="Image files or a directory of images")
    parser.add_argument("--output-dir", "-o", help="Output directory (default: <input>_compressed)")
    parser.add_argument("--quality", "-q", type=int, default=85, help="JPEG quality 1-100 (default: 85)")
    parser.add_argument("--max-width", "-w", type=int, default=1080, help="Max width in px (default: 1080)")
    args = parser.parse_args()

    image_exts = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff"}
    files = []

    for inp in args.inputs:
        if os.path.isdir(inp):
            for f in sorted(os.listdir(inp)):
                if os.path.splitext(f)[1].lower() in image_exts:
                    files.append(os.path.join(inp, f))
            if not args.output_dir:
                args.output_dir = inp.rstrip("/") + "_compressed"
        elif os.path.isfile(inp):
            files.append(inp)
        else:
            print(f"Warning: {inp} not found, skipping")

    if not files:
        print("No image files found.")
        sys.exit(1)

    out_dir = args.output_dir or os.path.join(os.path.dirname(files[0]), "compressed")
    os.makedirs(out_dir, exist_ok=True)

    print(f"Compressing {len(files)} images -> {out_dir}")
    results = []
    for f in files:
        name = os.path.splitext(os.path.basename(f))[0] + ".jpg"
        dst = os.path.join(out_dir, name)
        results.append(compress_image(f, dst, args.quality, args.max_width))

    print(f"\nDone. Output: {out_dir}")
    print("Compressed paths (for publish command):")
    print(",".join(results))


if __name__ == "__main__":
    main()
