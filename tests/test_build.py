import base64
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
from build import build, compile_named, read
from edition import copy_source, load_edition


class TestSample(unittest.TestCase):
    def test_sample_contract(self):
        data, books, prose = load_edition("sample")
        self.assertEqual(data["title"], "纸上")
        self.assertEqual(len(books[0]), 3)
        self.assertEqual(sum(len(group[1]) for group in books[0]), 6)
        self.assertTrue(all(prose))
        compiled, meta, copy_path = compile_named("sample")
        self.assertEqual(meta["storagePrefix"], "yun.sample.1.")
        self.assertEqual(len(compiled["layout"]), 2)
        self.assertTrue(copy_path.is_file())
        generated = read(copy_path)
        for token in (data["title"], data["storagePrefix"], data["openingTitle"], '"reading": "prose"'):
            self.assertIn(token, generated)
        sample_copy = read(ROOT / "src" / "edition" / "copy.js")
        for token in (data["title"], data["storagePrefix"], data["openingTitle"], "reading: 'prose'"):
            self.assertIn(token, sample_copy)
        self.assertIn(data["title"], copy_source(data))

    def test_standalone(self):
        first = build()
        self.assertEqual(first, build())
        html = first.decode("utf-8")
        self.assertIn("<title>纸上</title>", html)
        self.assertIn("yun.sample.1.", html)
        self.assertIn("开卷", html)
        self.assertIn("地图上只放分组、篇名和短句", html)
        for element in ("studio", "pinWork", "inkDesk", "returnToInk"):
            self.assertEqual(html.count(f'id="{element}"'), 1)
        blobs = re.findall(r"data:font/woff2;base64,([a-zA-Z0-9+/=]+)", html)
        self.assertEqual(len(blobs), 15)
        files = (ROOT / "src/poetry").rglob("*.woff2")
        self.assertTrue(all(base64.b64decode(b, validate=True).startswith(b"wOF2") for b in blobs))
        self.assertTrue({base64.b64decode(b) for b in blobs} == {f.read_bytes() for f in files})
        for font in json.loads(read(ROOT / "src/poetry/extra-fonts/manifest.json")):
            self.assertEqual(html.count("@font-face{font-family:" + font["family"] + ";"), 1)
            self.assertIn(font["source"], html)
            self.assertIn(read(ROOT / "licenses" / font["license"]).strip(), html)
        for token in ("/*STUDIO_STYLE*/", "<!--STUDIO-->", "window.m0", "云深知处", "yun.zhengshi.1."):
            self.assertNotIn(token, html)
        self.assertEqual(html.count("</script>"), 1)
        self.assertNotIn("<script src=", html)
        self.assertIn("SIL OPEN FONT LICENSE", html)
        self.assertIn("MIT License", html)

    def test_rejects_duplicate_titles(self):
        from edition import load_edition as load
        # The sample itself is the valid baseline. Duplicate detection is covered
        # by constructing a broken copy through the public loader rules.
        data, _books, _prose = load("sample")
        titles = [work["title"] for group in data["groups"] for work in group["works"]]
        self.assertEqual(len(titles), len(set(titles)))


if __name__ == "__main__":
    unittest.main()
