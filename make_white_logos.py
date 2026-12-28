import os
import re
import io
import sys
import urllib.request
from pathlib import Path
from PIL import Image

try:
    import cairosvg
    HAS_CAIROSVG = True
except ImportError:
    HAS_CAIROSVG = False

FILTER_SCRIPT = Path("filter_epg.py")
OUTPUT_DIR = Path("logos")
CANVAS_SIZE = 512
PADDING_RATIO = 0.08  # 8% white margin around logo
BG_COLOR = (255, 255, 255)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}


def safe_filename(channel_id: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", channel_id).strip("_")
    return f"{cleaned}.png"


def download_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=25) as resp:
        return resp.read()


def to_white_square_png(raw: bytes, url: str) -> Image.Image:
    # Handle SVG if present
    is_svg = url.lower().split("?")[0].endswith(".svg") or raw.lstrip()[:200].lower().startswith((b"<svg", b"<?xml"))
    if is_svg:
        if not HAS_CAIROSVG:
            raise RuntimeError("SVG logo mila hai, cairosvg install nahi hai.")
        raw = cairosvg.svg2png(bytestring=raw, output_width=CANVAS_SIZE * 2, output_height=CANVAS_SIZE * 2)

    img = Image.open(io.BytesIO(raw))

    # Convert palette/greyscale/alpha cleanly to RGBA
    if img.mode in ("P", "LA"):
        img = img.convert("RGBA")
    elif img.mode != "RGBA":
        img = img.convert("RGBA")

    # Trim extra transparent margins if any
    alpha = img.split()[-1]
    bbox = alpha.getbbox()
    if bbox:
        img = img.crop(bbox)

    # Composite onto white background
    flat = Image.new("RGB", img.size, BG_COLOR)
    flat.paste(img, mask=img.split()[-1])

    # Fit inside padded square white canvas
    max_inner = int(CANVAS_SIZE * (1.0 - 2 * PADDING_RATIO))
    flat.thumbnail((max_inner, max_inner), Image.Resampling.LANCZOS)

    canvas = Image.new("RGB", (CANVAS_SIZE, CANVAS_SIZE), BG_COLOR)
    offset_x = (CANVAS_SIZE - flat.width) // 2
    offset_y = (CANVAS_SIZE - flat.height) // 2
    canvas.paste(flat, (offset_x, offset_y))
    return canvas


def main():
    if not FILTER_SCRIPT.exists():
        print("ERROR: filter_epg.py nahi mila!", file=sys.stderr)
        sys.exit(1)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    text = FILTER_SCRIPT.read_text(encoding="utf-8")

    m = re.search(r'(CHANNELS_TEXT\s*=\s*""")(.*?)(""")', text, re.S)
    if not m:
        print("ERROR: CHANNELS_TEXT block filter_epg.py mein nahi mila!", file=sys.stderr)
        sys.exit(1)

    repo_raw_base = os.environ.get("REPO_RAW_BASE", "").rstrip("/")
    lines = [ln.strip() for ln in m.group(2).splitlines() if ln.strip()]

    updated_lines = []
    ok_count = 0
    fail_count = 0

    for line in lines:
        parts = line.split(" ", 1)
        ch_id = parts[0]
        url = parts[1].strip() if len(parts) > 1 else ""

        if not url:
            updated_lines.append(ch_id)
            continue

        # Agar pehle se isi repo ke logos/ folder ka URL hai to skip download
        if repo_raw_base and url.startswith(f"{repo_raw_base}/{OUTPUT_DIR.name}/"):
            updated_lines.append(f"{ch_id} {url}")
            ok_count += 1
            continue

        out_name = safe_filename(ch_id)
        out_path = OUTPUT_DIR / out_name

        try:
            raw = download_bytes(url)
            canvas = to_white_square_png(raw, url)
            canvas.save(out_path, format="PNG", optimize=True)
            ok_count += 1
            if repo_raw_base:
                new_url = f"{repo_raw_base}/{OUTPUT_DIR.name}/{out_name}"
                updated_lines.append(f"{ch_id} {new_url}")
            else:
                updated_lines.append(line)
            print(f"[OK] {ch_id} -> {out_path}")
        except Exception as e:
            fail_count += 1
            updated_lines.append(line)  # Fallback: keep original URL
            print(f"[FAIL] {ch_id} ({url}) -> {e}")

    if repo_raw_base:
        new_block = "\n" + "\n\n".join(updated_lines) + "\n"
        new_text = text[:m.start(2)] + new_block + text[m.end(2):]
        FILTER_SCRIPT.write_text(new_text, encoding="utf-8")
        print(f"filter_epg.py updated with {repo_raw_base}/{OUTPUT_DIR.name}/ URLs")

    print(f"\nDONE: {ok_count} OK, {fail_count} FAILED (total {len(lines)})")


if __name__ == "__main__":
    main()
