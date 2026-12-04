"""Validate the independently versioned photo-book cover and animal catalogs."""
import json
import re
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1] / "opponents"
PHOTOBOOK_URL = "https://raw.githubusercontent.com/shinp-dev/chanriva-content/main/opponents/photobook/"
PREFIX = PHOTOBOOK_URL + "covers/"
ANIMAL_PREFIX = PHOTOBOOK_URL + "animals/"
MAX_BYTES = 1024 * 1024
MAX_INDEX_BYTES = 128 * 1024
MAX_DIMENSION = 2048
MAX_ANIMAL_PHOTOS = 8
ID_RE = re.compile(r"[a-z0-9][a-z0-9_-]{0,63}")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def read_catalog(path, key, label):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Missing or untrusted {label}")
    if path.stat().st_size > MAX_INDEX_BYTES:
        raise ValueError(f"{label} exceeds 128 KiB")
    with path.open("rb") as source:
        raw = source.read(MAX_INDEX_BYTES + 1)
    if len(raw) > MAX_INDEX_BYTES:
        raise ValueError(f"{label} exceeds 128 KiB")
    catalog = json.loads(raw, object_pairs_hook=unique_object)
    if (not isinstance(catalog, dict) or set(catalog) != {"schemaVersion", key}
            or type(catalog["schemaVersion"]) is not int or catalog["schemaVersion"] != 1
            or not isinstance(catalog[key], dict)):
        raise ValueError(f"Invalid {label} schema")
    return catalog[key]


def validate_image(path, label):
    if (path.parent.is_symlink() or path.is_symlink()
            or not path.is_file() or not 0 < path.stat().st_size <= MAX_BYTES):
        raise ValueError(f"Missing, untrusted or oversized {label}")
    try:
        with Image.open(path) as image:
            if (image.format != "WEBP" or getattr(image, "n_frames", 1) != 1
                    or not 0 < image.width <= MAX_DIMENSION or not 0 < image.height <= MAX_DIMENSION):
                raise ValueError(f"Unsupported {label}")
            image.load()
    except (OSError, Image.DecompressionBombError) as exc:
        raise ValueError(f"Unsupported {label}") from exc


def validate_covers(root):
    book = root / "photobook"
    covers = read_catalog(book / "index.json", "covers", "photo-book")
    known = {p["id"] for p in json.loads((root / "index.json").read_text())["packs"]}
    for pack, url in covers.items():
        if ID_RE.fullmatch(pack) is None or pack not in known:
            raise ValueError(f"Unknown opponent pack ID: {pack}")
        pattern = re.escape(PREFIX + pack) + r"-v[1-9][0-9]*\.webp"
        if not isinstance(url, str) or re.fullmatch(pattern, url) is None:
            raise ValueError(f"Invalid cover URL for {pack}")
        validate_image(book / "covers" / url.removeprefix(PREFIX), f"cover image for {pack}")
    return len(covers)


def validate_animals(root):
    book = root / "photobook"
    path = book / "animals.json"
    # Older repositories/clients do not use the separate catalog at all.
    if not path.exists() and not path.is_symlink():
        return 0
    players = read_catalog(path, "players", "animal photo-book")
    manifest = json.loads((root / "packs" / "animal" / "manifest.json").read_text(
        encoding="utf-8"), object_pairs_hook=unique_object)
    known = {p["id"] for p in manifest["players"]}
    photo_count = 0
    for player, urls in players.items():
        if ID_RE.fullmatch(player) is None or player not in known:
            raise ValueError(f"Unknown animal player ID: {player}")
        if not isinstance(urls, list) or not 1 <= len(urls) <= MAX_ANIMAL_PHOTOS:
            raise ValueError(f"Expected 1–{MAX_ANIMAL_PHOTOS} animal photos for {player}")
        pattern = re.escape(ANIMAL_PREFIX + player) + r"-[a-z0-9]+(?:-[a-z0-9]+)*-v[1-9][0-9]*\.webp"
        seen = set()
        for url in urls:
            if not isinstance(url, str) or re.fullmatch(pattern, url) is None:
                raise ValueError(f"Invalid animal photo URL for {player}")
            if url in seen:
                raise ValueError(f"Duplicate animal photo URL for {player}")
            seen.add(url)
            photo = book / "animals" / url.removeprefix(ANIMAL_PREFIX)
            validate_image(photo, f"animal photo for {player}")
            photo_count += 1
    return photo_count


def validate(root=ROOT):
    count = validate_covers(root)
    validate_animals(root)
    return count


if __name__ == "__main__":
    print(f"Validated {validate_covers(ROOT)} photo-book covers and {validate_animals(ROOT)} animal photos")
