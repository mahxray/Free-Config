import base64
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import publish

NOW = 1_800_000_000

def item(uri="vless://fixture@example.com:443?security=tls", **changes):
    value = dict(id=hashlib.sha256(uri.encode()).hexdigest()[:32], uri=uri, name="Lord", latency_ms=100, updated=NOW)
    value.update(changes)
    return value

class PublishTests(unittest.TestCase):
    def test_snapshot_formats_agree_and_never_export_unknown_fields(self):
        with tempfile.TemporaryDirectory() as directory:
            count = publish.write_snapshot(dict(version=1, configs=[dict(item(), unexpected_private_field="do-not-export")]), directory, NOW)
            self.assertEqual(count, 1)
            root = Path(directory)
            feed = json.loads((root / "feed.json").read_text())
            self.assertNotIn("unexpected_private_field", feed["configs"][0])
            self.assertEqual((root / "configs.txt").read_bytes(), base64.b64decode((root / "base64.txt").read_bytes()))
            self.assertEqual(json.loads((root / "status.json").read_text())["count"], 1)
    def test_invalid_source_never_replaces_previous_snapshot(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory);(root / "feed.json").write_text("previous")
            for bad in [item(id="0"*32), item(latency_ms=True), item(latency_ms=-1), item(updated=NOW+301), item(uri="trojan://unsafe\nline")]:
                with self.subTest(bad=bad), self.assertRaises(ValueError):
                    publish.write_snapshot(dict(version=1, configs=[bad]), directory, NOW)
                self.assertEqual((root / "feed.json").read_text(), "previous")
    def test_stale_entries_expire_and_duplicate_ids_rejected(self):
        value = publish.validated_feed(dict(version=1, configs=[item(updated=NOW-86401)]), NOW)
        self.assertEqual(value["configs"], [])
        for value in [dict(version=2, configs=[]), dict(version=1, configs=[item(), item()]), dict(version=1, configs=[item(uri="hysteria2://unsupported")])]:
            with self.assertRaises(ValueError): publish.validated_feed(value, NOW)
    def test_empty_snapshot_is_explicit(self):
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual(publish.write_snapshot(dict(version=1, configs=[]), directory, NOW), 0)
            self.assertEqual((Path(directory) / "configs.txt").read_text(), "")

if __name__ == "__main__":unittest.main()
