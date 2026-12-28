#!/usr/bin/env python3
"""Offline tests for the metadata tools. No network."""
import copy
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_metadata
import update_latest

ROOT = Path(__file__).resolve().parent.parent


class MetadataTest(unittest.TestCase):
    def setUp(self):
        self.latest = json.loads((ROOT / "latest.json").read_text())
        self.models = json.loads((ROOT / "models.json").read_text())

    def test_committed_metadata_is_valid(self):
        self.assertEqual(check_metadata.check_latest(self.latest), [])
        self.assertEqual(check_metadata.check_models(self.models), [])

    def test_missing_hash_is_rejected(self):
        broken = copy.deepcopy(self.latest)
        del broken["sha256s"]["linux"]
        self.assertTrue(check_metadata.check_latest(broken))

    def test_mutable_model_url_is_rejected(self):
        broken = copy.deepcopy(self.models)
        broken["models"][0]["url"] = broken["models"][0]["url"].replace(
            self.models["revision"], "main")
        self.assertTrue(check_metadata.check_models(broken))

    def test_latest_from_release_uses_asset_digests(self):
        release = {"assets": [
            {"name": f"langplayer-whisper-plugin-{p}.zip",
             "browser_download_url": f"https://example.invalid/{p}.zip",
             "digest": "sha256:" + "a" * 64}
            for p in ("linux", "windows", "macos")]}
        latest = update_latest.latest_from_release("v9.9.9", release)
        self.assertEqual(latest["version"], "9.9.9")
        self.assertEqual(set(latest["sha256s"]), {"linux", "windows", "macos"})

    def test_latest_from_release_requires_digests(self):
        release = {"assets": [
            {"name": f"langplayer-whisper-plugin-{p}.zip",
             "browser_download_url": "https://example.invalid/x.zip"}
            for p in ("linux", "windows", "macos")]}
        with self.assertRaises(SystemExit):
            update_latest.latest_from_release("v9.9.9", release)


if __name__ == "__main__":
    unittest.main()
