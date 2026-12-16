"""Add a photo to photos/index.html: writes a 2000 px copy (photos/full) and a 1000 px copy (photos/small), drops all
metadata (including GPS), and inserts it at the top of the page (newest first).

    python tools/add_photo.py ~/Pictures/IMG_1234.jpg "Yosemite, 2025" [--page sierra-nevada] [--alt "Half Dome at sunset"]

--page names the album page (photos/<page>.html); the default is the favorites page (photos/index.html). Add a
photo twice to show it in both.

Needs Pillow (pip install pillow)."""
import argparse
import html
import re
import unicodedata
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
SIZES = {"full": 2000, "small": 1000}
MARKER = "<!-- PHOTOS START -->\n"


def slug(text: str) -> str:
    ascii_text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_text.lower()).strip("-")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("image", type=Path)
    parser.add_argument("caption", help='Shown under the photo, e.g. "Yosemite, 2025"')
    parser.add_argument("--page", default="index", help="Album page, e.g. eastern-sierra (default: favorites)")
    parser.add_argument("--alt", help="Description for screen readers (defaults to the caption)")
    args = parser.parse_args()

    image = ImageOps.exif_transpose(Image.open(args.image)).convert("RGB")
    name = f"{slug(args.caption) or 'photo'}-{slug(args.image.stem)}.jpg"
    widths = {}
    for folder, edge in SIZES.items():
        copy = image.copy()
        copy.thumbnail((edge, edge), Image.LANCZOS)
        (ROOT / "photos" / folder).mkdir(exist_ok=True)
        copy.save(ROOT / "photos" / folder / name, "JPEG", quality=82, optimize=True, progressive=True)
        widths[folder] = copy.size[0]
        if folder == "full":
            width, height = copy.size

    alt = html.escape(args.alt or args.caption)
    figure = (f'        <figure><img src="full/{name}" srcset="small/{name} {widths['small']}w, full/{name} {widths['full']}w" '
              f'sizes="(max-width: 1000px) 100vw, 1000px" width="{width}" height="{height}" loading="lazy" '
              f'alt="{alt}"><figcaption>{html.escape(args.caption)}</figcaption></figure>\n')
    page = ROOT / "photos" / f"{args.page}.html"
    text = page.read_text()
    assert MARKER in text, f"PHOTOS START marker missing from {page}"
    page.write_text(text.replace(MARKER, MARKER + figure, 1))
    print(f"added {name} ({width}x{height})")


if __name__ == "__main__":
    main()
