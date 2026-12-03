"""Validate the optional, independently versioned photo-book cover catalog."""
import json
import re
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1] / "opponents"
PREFIX = "https://raw.githubusercontent.com/shinp-dev/chanriva-content/main/opponents/photobook/covers/"
MAX_BYTES = 1024 * 1024
MAX_INDEX_BYTES = 128 * 1024
MAX_DIMENSION = 2048
ID_RE = re.compile(r"[a-z0-9][a-z0-9_-]{0,63}")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def validate(root=ROOT):
    book = root / "photobook"
    raw = (book / "index.json").read_bytes()
    if len(raw) > MAX_INDEX_BYTES:
        raise ValueError("Photo-book index exceeds 128 KiB")
    index = json.loads(raw, object_pairs_hook=unique_object)
    if (not isinstance(index, dict) or set(index) != {"schemaVersion", "covers"}
            or type(index["schemaVersion"]) is not int or index["schemaVersion"] != 1
            or not isinstance(index["covers"], dict)):
        raise ValueError("Invalid photo-book schema")
    known = {p["id"] for p in json.loads((root / "index.json").read_text())["packs"]}
    for pack, url in index["covers"].items():
        if ID_RE.fullmatch(pack) is None or pack not in known:
            raise ValueError(f"Unknown opponent pack ID: {pack}")
        pattern = re.escape(PREFIX + pack) + r"-v[1-9][0-9]*\.webp"
        if not isinstance(url, str) or re.fullmatch(pattern, url) is None:
            raise ValueError(f"Invalid cover URL for {pack}")
        cover = book / "covers" / url.removeprefix(PREFIX)
        if cover.is_symlink() or not cover.is_file() or not 0 < cover.stat().st_size <= MAX_BYTES:
            raise ValueError(f"Missing, untrusted or oversized cover for {pack}")
        with Image.open(cover) as image:
            if (image.format != "WEBP" or getattr(image, "n_frames", 1) != 1
                    or not 0 < image.width <= MAX_DIMENSION or not 0 < image.height <= MAX_DIMENSION):
                raise ValueError(f"Unsupported cover image for {pack}")
            image.load()
    return len(index["covers"])


if __name__ == "__main__":
    print(f"Validated {validate()} photo-book covers")
