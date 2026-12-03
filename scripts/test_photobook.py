import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from photobook import PREFIX, validate


class PhotobookValidationTest(unittest.TestCase):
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
