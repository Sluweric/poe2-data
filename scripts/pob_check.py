#!/usr/bin/env python3
"""Has Path of Building PoE2 moved on? Checks GitHub (no login, no API) against what this repo was built with.

  python3 -I scripts/pob_check.py            report as JSON
  python3 -I scripts/pob_check.py --update   also re-run pob/setup.sh when PoB changed (needs a Linux shell)

Exit code: 0 = nothing new, 10 = new PoB commit or release only, 20 = PoB has a newer passive tree than our data
(for 1.0: rebuild with scripts/update.sh, re-run pob/setup.sh, recheck docs/pob.md and the tree docs).
State of the last check is kept in sources/pob-state.json (commit it so the next run compares against it).
"""
import json, re, subprocess, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2"
RAW = "https://raw.githubusercontent.com/PathOfBuildingCommunity/PathOfBuilding-PoE2/dev/src/GameVersions.lua"
STATE = ROOT / "sources" / "pob-state.json"


def git_ls_remote(*refs):
    out = subprocess.run(["git", "ls-remote", *refs], capture_output=True, text=True, timeout=60).stdout
    return [line.split("\t") for line in out.splitlines() if "\t" in line]


def vkey(tag):
    return [int(x) for x in re.findall(r"\d+", tag)]


def main():
    lua = urllib.request.urlopen(RAW, timeout=60).read().decode("utf-8", "replace")
    trees = re.findall(r'"([0-9]+_[0-9]+)"', re.search(r"treeVersionList = \{([^}]*)\}", lua).group(1))
    dev = git_ls_remote(REPO, "refs/heads/dev")
    # release version = master branch manifest (tags also include old PoE1 PoB versions, so they are not used)
    man_xml = urllib.request.urlopen(RAW.replace("/dev/src/GameVersions.lua", "/master/manifest.xml"),
                                     timeout=60).read().decode("utf-8", "replace")
    rel = re.search(r'Version number="([^"]+)"', man_xml)
    now = {"dev_commit": dev[0][0] if dev else None, "latest_release": rel.group(1) if rel else None,
           "latest_tree": trees[-1] if trees else None}
    # tree our data was built from (scripts/fetch.py records it in the manifest)
    label = (ROOT / "VERSION").read_text().split()[0]
    man = ROOT / "sources" / f"manifest-{label}.json"
    data_tree = json.loads(man.read_text()).get("pob_tree_version") if man.exists() else None
    old = json.loads(STATE.read_text()) if STATE.exists() else {}
    report = {**now, "data_tree": data_tree, "previous": old,
              "new_tree": bool(data_tree and now["latest_tree"] and vkey(now["latest_tree"]) > vkey(data_tree)),
              "changed": {k: (old.get(k), v) for k, v in now.items() if old.get(k) != v}}
    STATE.write_text(json.dumps(now, indent=1) + "\n")
    if "--update" in sys.argv and report["changed"]:
        r = subprocess.run(["bash", str(ROOT / "pob" / "setup.sh")], capture_output=True, text=True)
        report["setup"] = (r.stdout + r.stderr).strip().splitlines()[-3:]
    print(json.dumps(report, indent=1))
    sys.exit(20 if report["new_tree"] else 10 if report["changed"] else 0)


if __name__ == "__main__":
    main()
