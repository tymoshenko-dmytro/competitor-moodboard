#!/usr/bin/env python3
"""
convert_to_webp.py — Batch JPEG → WebP converter for competitor moodboard screenshots
Run this in the same folder as competitive_board.html (next to the screenshots/ folder).

Usage:
    python3 convert_to_webp.py                  # quality 80, converts all .jpg
    python3 convert_to_webp.py --quality 75     # more aggressive compression
    python3 convert_to_webp.py --quality 85     # higher quality
    python3 convert_to_webp.py --dry-run        # preview what would be converted
    python3 convert_to_webp.py --delete-jpg     # remove JPEGs after conversion

Requires: pip3 install Pillow
"""

import os
import sys
import argparse
import glob

try:
    from PIL import Image
except ImportError:
    print("ERROR: Pillow not installed. Run:  pip3 install Pillow")
    sys.exit(1)


def human_size(n_bytes):
    for unit in ("B", "KB", "MB", "GB"):
        if abs(n_bytes) < 1024:
            return f"{n_bytes:.1f} {unit}"
        n_bytes /= 1024
    return f"{n_bytes:.1f} TB"


def convert_jpg_to_webp(jpg_path, quality, dry_run):
    webp_path = os.path.splitext(jpg_path)[0] + ".webp"

    jpg_size = os.path.getsize(jpg_path)

    if dry_run:
        print(f"  [dry-run] {jpg_path}  →  {webp_path}")
        return jpg_size, 0, True  # pretend savings = original size for dry-run total

    if os.path.exists(webp_path):
        webp_size = os.path.getsize(webp_path)
        saving = jpg_size - webp_size
        pct = saving / jpg_size * 100 if jpg_size else 0
        print(f"  [skip]    {os.path.basename(jpg_path)}  →  already exists "
              f"({human_size(jpg_size)} → {human_size(webp_size)}, {pct:+.0f}%)")
        return jpg_size, webp_size, False

    try:
        with Image.open(jpg_path) as img:
            img = img.convert("RGB")  # ensure no alpha/EXIF issues
            img.save(webp_path, "WEBP", quality=quality, method=6)

        webp_size = os.path.getsize(webp_path)
        saving = jpg_size - webp_size
        pct = saving / jpg_size * 100 if jpg_size else 0
        sym = "↓" if saving > 0 else "↑"
        print(f"  {sym}  {os.path.basename(jpg_path):<55s}  "
              f"{human_size(jpg_size):>8s} → {human_size(webp_size):>8s}  "
              f"({pct:+.0f}%)")
        return jpg_size, webp_size, True
    except Exception as e:
        print(f"  [ERROR]   {jpg_path}: {e}")
        return jpg_size, jpg_size, False


def main():
    parser = argparse.ArgumentParser(description="Batch JPEG → WebP converter for moodboard screenshots")
    parser.add_argument("--quality", "-q", type=int, default=80,
                        help="WebP quality (1–100, default: 80)")
    parser.add_argument("--dry-run", "-n", action="store_true",
                        help="List what would be converted without doing it")
    parser.add_argument("--delete-jpg", action="store_true",
                        help="Delete original JPEG after successful conversion")
    parser.add_argument("--screenshots-dir", default="./screenshots",
                        help="Path to screenshots folder (default: ./screenshots)")
    args = parser.parse_args()

    shots_dir = args.screenshots_dir
    if not os.path.isdir(shots_dir):
        print(f"ERROR: screenshots directory not found: {shots_dir}")
        print("Make sure you run this script from the same folder as competitive_board.html")
        sys.exit(1)

    # Find all .jpg files recursively
    jpg_files = sorted(glob.glob(os.path.join(shots_dir, "**", "*.jpg"), recursive=True))
    if not jpg_files:
        print(f"No .jpg files found in {shots_dir}")
        sys.exit(0)

    print(f"Found {len(jpg_files)} JPEG files in {shots_dir}/")
    print(f"Converting to WebP at quality={args.quality}"
          + (" [DRY RUN]" if args.dry_run else "") + "\n")

    total_jpg  = 0
    total_webp = 0
    converted  = 0
    skipped    = 0

    # Group by company folder for nicer output
    current_dir = None
    for jpg_path in jpg_files:
        folder = os.path.dirname(jpg_path)
        if folder != current_dir:
            current_dir = folder
            print(f"\n── {os.path.relpath(folder, shots_dir)} ──")

        jpg_sz, webp_sz, was_converted = convert_jpg_to_webp(
            jpg_path, args.quality, args.dry_run
        )
        total_jpg  += jpg_sz
        total_webp += webp_sz if webp_sz else jpg_sz
        if was_converted:
            converted += 1
        else:
            skipped += 1

        # Delete original if requested and conversion succeeded
        if args.delete_jpg and was_converted and not args.dry_run:
            webp_path = os.path.splitext(jpg_path)[0] + ".webp"
            if os.path.exists(webp_path) and os.path.getsize(webp_path) > 1000:
                os.remove(jpg_path)

    # ── Summary ───────────────────────────────────────────────────────────────
    total_saving = total_jpg - total_webp
    pct = total_saving / total_jpg * 100 if total_jpg else 0

    print(f"""
{'='*60}
SUMMARY{"  [DRY RUN]" if args.dry_run else ""}
{'='*60}
  JPEG files found : {len(jpg_files)}
  Converted        : {converted}
  Skipped (exist)  : {skipped}
  Total JPEG size  : {human_size(total_jpg)}
  Total WebP size  : {human_size(total_webp)} (estimated for dry-run)
  Total savings    : {human_size(total_saving)} ({pct:.1f}%)
{'='*60}
""")

    if not args.dry_run and converted > 0:
        print("WebP files are ready. The moodboard HTML will now try .webp first,")
        print("then fall back to .jpg automatically for any that are missing.")


if __name__ == "__main__":
    main()
