"""Package the evaluation entry without tests, builds or review claims."""

import hashlib
import json
from pathlib import Path
import sys
import tarfile

ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parents[1]
OUTPUT = ROOT / "authoring/private/publication"
sys.path.insert(0, str(WORKSPACE / "clod"))
sys.path.insert(0, str(WORKSPACE / "tools"))

from clod.bundle import pack
from publish_catalogue import recipe_entry

manifest = json.loads((ROOT / "component.json").read_text())
if not manifest["verification"]:
    base = WORKSPACE / ".omo/foundation-release-20261203/published-store/objects/d72d6f07766a6d5afdfed54a8b7ed08ccd4d81eba1541d0d39a4bd256d0ef978.tar"
    with tarfile.open(base) as archive:
        manifest["verification"] = json.load(archive.extractfile("component.json"))["verification"]
lock_digest = hashlib.sha256((ROOT / "implementation/package-lock.json").read_bytes()).hexdigest()
for record in manifest["upstream"]:
    if record.get("delivery", {}).get("lock") == "implementation/package-lock.json":
        record["delivery"]["digest"] = lock_digest
(ROOT / "component.json").write_text(json.dumps(manifest, separators=(",", ":"), ensure_ascii=False) + "\n")
reference = pack(ROOT, OUTPUT / "store")
entry, uploads = recipe_entry(reference, OUTPUT / "store", quality=None)
(OUTPUT / "entry.json").write_text(json.dumps(entry, separators=(",", ":")) + "\n")
(OUTPUT / "reference.json").write_text(json.dumps(reference, indent=2) + "\n")
assets = OUTPUT / "images"
assets.mkdir(exist_ok=True)
rows = []
for digest, data, content_type in uploads:
    target = assets / digest
    target.write_bytes(data)
    rows.append({"sha256": digest, "contentType": content_type, "file": str(target)})
(OUTPUT / "uploads.json").write_text(json.dumps(rows, indent=2) + "\n")
print(json.dumps(reference))
