"""Build a matched pair in a clean working directory on macOS."""
import hashlib
import itertools
import json
import os
from pathlib import Path
import re
import subprocess

root = Path(__file__).resolve().parent
previous = Path("previous.json")
old = json.loads(previous.read_text()) if previous.exists() else None
versions = {}
inputs = []
assets = {}

for region, filename, title, minimum in [
    ("global", "base.txt", "EasyList", 70000),
    ("china", "easylistchina.txt", "EasyList China", 12000),
]:
    text = Path(filename).read_text(encoding="utf-8")
    if f"! Title: {title}\n" not in text or len(text.splitlines()) < minimum:
        raise ValueError(f"Missing or incomplete {title}")
    versions[region] = re.search(r"^! Version: (\d+)$", text, re.M)[1]
    inputs.append(text)
    Path("combined.txt").write_text("\n".join(inputs), encoding="utf-8")
    output = Path(region + ".json")
    subprocess.run(["./ConverterTool", "convert", "-s", "15", "--input-path",
                    "combined.txt", "--safari-rules-json-path", str(output)], check=True)
    rules = json.loads(output.read_bytes())
    baseline = old["assets"][region]["count"] if old else 0
    if not max(45000, baseline * 0.8) <= len(rules) <= 150000:
        raise ValueError(f"Unexpected {region} count {len(rules)}")
    if region == "china" and len(rules) <= assets["global"]["count"]:
        raise ValueError("Missing Chinese supplement")

    # Stabilize unordered cosmetic groups without moving any exception.
    encoded = []
    for action, group in itertools.groupby(rules, lambda rule: rule["action"]["type"]):
        if action not in {"block", "css-display-none", "ignore-previous-rules"}:
            raise ValueError(action)
        rows = [json.dumps(rule, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
                for rule in group]
        encoded.extend(sorted(rows) if action == "css-display-none" else rows)
    data = ("[" + ",".join(encoded) + "]").encode()
    output.write_bytes(data)
    subprocess.run(["swift", str(root / "validate.swift"), str(output)], check=True)
    assets[region] = dict(count=len(rules), bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    print(region, assets[region])

if not old or assets != old["assets"]:
    manifest = dict(tag=os.getenv("RULE_TAG", "local"), versions=versions, assets=assets)
    Path("version.json").write_text(json.dumps(manifest, indent=2) + "\n")
else:
    print("Unchanged")
