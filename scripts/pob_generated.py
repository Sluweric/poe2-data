#!/usr/bin/env python3
"""Save the uniques Path of Building generates at runtime (Megalomaniac, Prism of Belief, Grip of Kulemak, ...)
into raw/<label>/pob-generated/Generated.json and record it in the manifests. The PoB data export has an empty
Generated.json, so without this step those 8 uniques are missing. Needs PoB set up (bash pob/setup.sh).

  python3 -I scripts/pob_generated.py [<label>]      (default: VERSION)
"""
import hashlib, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
label = sys.argv[1] if len(sys.argv) > 1 else (ROOT / "VERSION").read_text().split()[0]
r = subprocess.run(["bash", str(ROOT / "pob/run.sh"), "export_generated_uniques.lua"], capture_output=True, text=True)
items = json.loads(r.stdout or "[]")
if not items:
    sys.exit("PoB not available or produced nothing; generated uniques skipped. " + r.stderr[-500:])
data = json.dumps(items, ensure_ascii=False).encode("utf-8")
dest = ROOT / "raw" / label / "pob-generated" / "Generated.json"
dest.parent.mkdir(parents=True, exist_ok=True)
dest.write_bytes(data)
entry = {"path": "pob-generated/Generated.json", "url": "local Path of Building: data.uniques.generated",
         "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
for m in [ROOT / "raw" / label / "manifest.json", ROOT / "sources" / f"manifest-{label}.json"]:
    if m.exists():
        d = json.loads(m.read_text())
        d["files"] = [x for x in d["files"] if x["path"] != entry["path"]] + [entry]
        m.write_text(json.dumps(d, indent=1))
print(f"saved {len(items)} generated uniques: " + ", ".join(t.split(chr(10))[0] for t in items))
