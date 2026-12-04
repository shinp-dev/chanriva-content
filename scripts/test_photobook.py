import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from photobook import ANIMAL_PREFIX, MAX_BYTES, MAX_INDEX_BYTES, PREFIX, validate, validate_animals


class PhotobookFixture(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.book = self.root / "photobook"
        self.covers = self.book / "covers"
        self.covers.mkdir(parents=True)
        (self.root / "index.json").write_text('{"packs":[{"id":"animal"}]}')
        self.image = self.covers / "animal-v1.webp"
        Image.new("RGB", (24, 36)).save(self.image, "WEBP")
        self.index = {"schemaVersion": 1, "covers": {"animal": PREFIX + "animal-v1.webp"}}

    def save(self):
        (self.book / "index.json").write_text(json.dumps(self.index))



class PhotobookValidationTest(PhotobookFixture):
    def test_valid_optional_subset(self):
        self.save()
        self.assertEqual(validate(self.root), 1)
        self.index["covers"] = {}
        self.save()
        self.assertEqual(validate(self.root), 0)

    def test_unknown_pack(self):
        self.index["covers"] = {"missing": PREFIX + "missing-v1.webp"}
        self.save()
        with self.assertRaisesRegex(ValueError, "Unknown opponent"):
            validate(self.root)

    def test_invalid_urls(self):
        for url in [PREFIX + "animal-v0.webp", PREFIX + "animal-v1.webp?x=1",
                    PREFIX + "../animal-v1.webp", PREFIX + "other-v1.webp",
                    "https://example.com/animal-v1.webp"]:
            with self.subTest(url=url):
                self.index["covers"]["animal"] = url
                self.save()
                with self.assertRaisesRegex(ValueError, "Invalid cover URL"):
                    validate(self.root)

    def test_wrong_or_invalid_webp(self):
        self.save()
        Image.new("RGB", (24, 36)).save(self.image, "PNG")
        with self.assertRaisesRegex(ValueError, "Unsupported cover image"):
            validate(self.root)

    def test_unsupported_schema(self):
        self.index["schemaVersion"] = True
        self.save()
        with self.assertRaisesRegex(ValueError, "Invalid photo-book schema"):
            validate(self.root)


class AnimalPhotobookValidationTest(PhotobookFixture):
    def setUp(self):
        super().setUp()
        self.save()
        self.assets = self.book / "animals"
        self.assets.mkdir()
        self.sidecar = self.book / "animals.json"
        manifest = self.root / "packs" / "animal" / "manifest.json"
        manifest.parent.mkdir(parents=True)
        manifest.write_text('{"players":[{"id":"chick"},{"id":"wild-chick"}]}')
        self.first = self.assets / "chick-portrait-v1.webp"
        self.second = self.assets / "chick-evening-light-v2.webp"
        for path in (self.first, self.second):
            Image.new("RGB", (24, 36)).save(path, "WEBP")
        self.catalog = {"schemaVersion": 1, "players": {
            "chick": [ANIMAL_PREFIX + self.second.name, ANIMAL_PREFIX + self.first.name]
        }}

    def save_animals(self):
        self.sidecar.write_text(json.dumps(self.catalog))

    def test_absent_or_empty_sidecar(self):
        self.assertEqual(validate(self.root), 1)
        self.assertEqual(validate_animals(self.root), 0)
        self.catalog["players"] = {}
        self.save_animals()
        self.assertEqual(validate(self.root), 1)
        self.assertEqual(validate_animals(self.root), 0)

    def test_valid_ordered_animal_subset(self):
        wild = self.assets / "wild-chick-play-v1.webp"
        Image.new("RGB", (24, 36)).save(wild, "WEBP")
        self.catalog["players"]["wild-chick"] = [ANIMAL_PREFIX + wild.name]
        self.save_animals()
        before = self.sidecar.read_bytes()
        self.assertEqual(validate(self.root), 1)
        self.assertEqual(validate_animals(self.root), 3)
        self.assertEqual(before, self.sidecar.read_bytes())

    def test_unknown_animal(self):
        self.catalog["players"] = {"missing": [ANIMAL_PREFIX + "missing-portrait-v1.webp"]}
        self.save_animals()
        with self.assertRaisesRegex(ValueError, "Unknown animal player ID"):
            validate(self.root)

    def test_invalid_sidecar_shape(self):
        for catalog in [[], {"schemaVersion": True, "players": {}},
                        {"schemaVersion": 2, "players": {}},
                        {"schemaVersion": 1, "players": []},
                        {"schemaVersion": 1, "players": {}, "other": None}]:
            with self.subTest(catalog=catalog):
                self.catalog = catalog
                self.save_animals()
                with self.assertRaisesRegex(ValueError, "Invalid animal photo-book schema"):
                    validate(self.root)

    def test_cardinality_and_duplicate_url(self):
        for invalid in [[], "not an array", [ANIMAL_PREFIX + self.first.name] * 9]:
            with self.subTest(invalid=invalid):
                self.catalog["players"]["chick"] = invalid
                self.save_animals()
                with self.assertRaisesRegex(ValueError, "Expected 1–8 animal photos"):
                    validate(self.root)
        self.catalog["players"]["chick"] = [ANIMAL_PREFIX + self.first.name] * 2
        self.save_animals()
        with self.assertRaisesRegex(ValueError, "Duplicate animal photo URL"):
            validate(self.root)

    def test_invalid_animal_photo_urls(self):
        for bad in [None, ANIMAL_PREFIX + "wild-chick-portrait-v1.webp",
                    ANIMAL_PREFIX + "chick-portrait-v0.webp",
                    ANIMAL_PREFIX + "chick-portrait-v01.webp",
                    ANIMAL_PREFIX + "chick-portrait-v1.webp#f",
                    ANIMAL_PREFIX + "../animals/chick-portrait-v1.webp",
                    ANIMAL_PREFIX + "chick-portrait-v1.webp%3F",
                    ANIMAL_PREFIX + "chick--portrait-v1.webp",
                    "https://example.com/chick-portrait-v1.webp"]:
            with self.subTest(bad=bad):
                self.catalog["players"]["chick"] = [bad]
                self.save_animals()
                with self.assertRaisesRegex(ValueError, "Invalid animal photo URL"):
                    validate(self.root)

    def test_malformed_duplicate_keys_and_oversized_sidecar(self):
        for raw, error in [
            ('{"schemaVersion":1,"players":{"chick":[],"chick":[]}}', "Duplicate JSON key"),
            ('[ unfinished', "Expecting value"),
            (' ' * (MAX_INDEX_BYTES + 1), "exceeds 128 KiB"),
        ]:
            with self.subTest(error=error):
                self.sidecar.write_text(raw)
                with self.assertRaisesRegex(ValueError, error):
                    validate(self.root)

    def test_file_must_be_present_within_size_limit(self):
        self.save_animals()
        self.first.unlink()
        with self.assertRaisesRegex(ValueError, "Missing, untrusted or oversized animal photo"):
            validate(self.root)
        self.first.write_bytes(b"x" * (MAX_BYTES + 1))
        with self.assertRaisesRegex(ValueError, "Missing, untrusted or oversized animal photo"):
            validate(self.root)

    def test_invalid_image_payload(self):
        self.save_animals()
        for sz, fmt in [((24, 36), "PNG"), ((2049, 1), "WEBP")]:
            with self.subTest(sz=sz, fmt=fmt):
                Image.new("RGB", sz).save(self.first, fmt)
                with self.assertRaisesRegex(ValueError, "Unsupported animal photo"):
                    validate(self.root)
        self.first.write_bytes(b"invalid")
        with self.assertRaisesRegex(ValueError, "Unsupported animal photo"):
            validate(self.root)

    def test_animation_is_rejected(self):
        self.save_animals()
        frame = Image.new("RGB", (24, 36), "black")
        frame.save(self.first, "WEBP", save_all=True,
                   append_images=[Image.new("RGB", (24, 36), "white")], duration=100)
        with self.assertRaisesRegex(ValueError, "Unsupported animal photo"):
            validate(self.root)

    def test_catalog_and_assets_must_not_be_symlinks(self):
        target = self.root / "other.json"
        target.write_text(json.dumps(self.catalog))
        try:
            self.sidecar.symlink_to(target)
        except (OSError, NotImplementedError):
            self.skipTest("symlinks unavailable")
        with self.assertRaisesRegex(ValueError, "untrusted animal photo-book"):
            validate(self.root)
        self.sidecar.unlink()
        self.save_animals()
        target = self.root / "other.webp"
        self.first.rename(target)
        self.first.symlink_to(target)
        with self.assertRaisesRegex(ValueError, "untrusted or oversized animal photo"):
            validate(self.root)
