"""Exercise the publisher without fetching sources or modifying the working tree."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from release import next_manifest

root = Path(__file__).resolve().parent


class ReleaseTests(unittest.TestCase):
    def test_order(self):
        versions = {"global": "202602010000", "china": "202602010001"}
        legacy = dict(versions=versions, assets={"rules": 1})
        first = next_manifest(legacy, versions, {"rules": 2})
        self.assertEqual(first["releaseID"], 1)
        self.assertIsNone(next_manifest(first, versions, first["assets"]))
        older = dict(versions, china="202501010000")
        with self.assertRaises(ValueError):
            next_manifest(first, older, legacy["assets"])
        reverted = next_manifest(first, older, legacy["assets"], rollback=True)
        self.assertEqual(reverted["releaseID"], 2)
        self.assertEqual(next_manifest(reverted, versions, first["assets"])["releaseID"], 3)

    def test_rollback(self):
        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp)
            for name in ("release.py", "validate.swift", "version.json", "global.json", "china.json"):
                shutil.copy(root / name, repo)

            def git(*args):
                subprocess.run(["git", "-c", "user.name=Fixture", "-c", "user.email=test@example.invalid",
                                "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", *args],
                               cwd=repo, check=True, capture_output=True)

            git("init")
            git("add", ".")
            git("commit", "-m", "fixture")
            path = repo / "version.json"
            good = json.loads(path.read_text())
            newer = json.loads(path.read_text())
            newer["releaseID"] = 20
            newer["versions"]["global"] = "209901010000"
            rules = repo / "global.json"
            data = rules.read_bytes() + b"\n"
            rules.write_bytes(data)
            newer["assets"]["global"].update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
            path.write_text(json.dumps(newer))
            git("commit", "-am", "newer fixture")
            command = ["python3", "release.py", "--rollback", "HEAD~1"]
            subprocess.run(command, cwd=repo, check=True)
            self.assertEqual(json.loads(path.read_text()), dict(good, releaseID=21))
            self.assertEqual(rules.read_bytes(), (root / "global.json").read_bytes())
            self.assertNotEqual(subprocess.run(command, cwd=repo, capture_output=True).returncode, 0)
            self.assertEqual(json.loads(path.read_text()), dict(good, releaseID=21))


if __name__ == "__main__":
    unittest.main()
