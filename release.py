"""Publish both regions under one increasing ID, including explicit rollbacks."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile


def next_manifest(previous, versions, assets, *, rollback=False):
    for region in ("global", "china"):
        if not re.fullmatch(r"[0-9]{12}", versions[region]):
            raise ValueError(f"Invalid source version for {region}")
        if previous and not rollback and versions[region] < previous["versions"][region]:
            raise ValueError(f"Stale {region} input. Use the explicit rollback command to restore old rules.")
    if previous and previous["assets"] == assets:
        return None
    last = previous.get("releaseID", 0) if previous else 0
    if type(last) is not int or not 0 <= last < 2**63 - 1:
        raise ValueError("Invalid release ID")
    return dict(releaseID=last + 1, versions=versions, assets=assets)


def rollback(commit):
    root = Path(__file__).resolve().parent

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=root)

    files = ("global.json", "china.json", "version.json")
    if git("status", "--porcelain", "--", *files):
        raise ValueError("Commit or save pending rule changes before rollback")
    revision = git("rev-parse", "--verify", "--end-of-options", commit + "^{commit}").decode().strip()
    previous = json.loads((root / "version.json").read_bytes())
    target = json.loads(git("show", revision + ":version.json"))
    manifest = next_manifest(previous, target["versions"], target["assets"], rollback=True)
    if manifest is None:
        print("Unchanged")
        return
    with tempfile.TemporaryDirectory(dir=root) as temp:
        stage = Path(temp)
        for region in ("global", "china"):
            path = stage / (region + ".json")
            data = git("show", revision + ":" + path.name)
            asset = manifest["assets"][region]
            if (len(data) != asset["bytes"] or hashlib.sha256(data).hexdigest() != asset["sha256"]
                    or len(json.loads(data)) != asset["count"] or asset["count"] < 45000):
                raise ValueError(f"Invalid {region} rules")
            path.write_bytes(data)
            subprocess.run(["swift", root / "validate.swift", path], check=True)
        (stage / "version.json").write_text(json.dumps(manifest, indent=2) + "\n")
        for name in files:
            (stage / name).replace(root / name)
    print("Prepared rollback release", manifest["releaseID"])


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "--rollback":
        sys.exit("Usage: python3 release.py --rollback <known-good-commit>")
    rollback(sys.argv[2])
