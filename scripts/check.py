#!/usr/bin/env python3
"""Sanity checks for the repo, run before every push and on every pull request (GitHub Actions).

Usage: python3 -I scripts/check.py [--base <git ref>]

Checks:
  - every data/ and indexes/ .jsonl line and .json file parses
  - BUILD_INFO.json counts match the files
  - with --base (e.g. origin/main): no data file lost more than 20% of its lines, unless VERSION changed
  - price snapshots: every data/market/*.jsonl has a .meta.json with a matching row count
  - every doc in docs/ has front matter with verified_patch, confidence, sources
  - every file in sources/patch-notes/ has front matter with source and fetched
  - every repo path named in backticks in CLAUDE.md exists
  - every script in scripts/ compiles
  - data/synergy/ matches what scripts/synergy.py build generates now, and curated entries are complete
  - links between tables (scripts/db.py, built in memory): a link that points nowhere is an ERROR when it
    means a build bug, a WARN when it is a known source gap; coverage per table is printed
Exit code 1 if any ERROR; WARN lines do not fail the check.
"""
import json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
errors, warnings = [], []
COUNT_FILES = {"tree_nodes": "data/tree/nodes.jsonl", "active_gems": "data/skills/actives.jsonl",
               "support_gems": "data/skills/supports.jsonl", "equipment_bases": "data/items/bases.jsonl",
               "currency_like": "data/items/currency.jsonl", "uniques": "data/uniques/uniques.jsonl"}
MAX_DROP = 0.20


def err(msg):
    errors.append(msg)


def warn(msg):
    warnings.append(msg)


def rel(p):
    return p.relative_to(ROOT).as_posix()


def tracked(pattern):
    out = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", pattern], cwd=ROOT, capture_output=True, text=True).stdout
    return [ROOT / line for line in out.splitlines() if line]


def git_show(ref, path):
    r = subprocess.run(["git", "show", f"{ref}:{path}"], cwd=ROOT, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def front_matter(path):
    txt = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", txt, re.S)
    if not m:
        return None
    return {k.strip(): v.strip() for k, v in (line.split(":", 1) for line in m.group(1).splitlines() if ":" in line)}


def line_counts():
    counts = {}
    for p in tracked("data/**.jsonl") + tracked("indexes/**.jsonl"):
        n = 0
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            n += 1
            try:
                if not isinstance(json.loads(line), dict):
                    err(f"{rel(p)}:{i} is not a JSON object")
            except json.JSONDecodeError as e:
                err(f"{rel(p)}:{i} does not parse: {e}")
        counts[rel(p)] = n
    for p in tracked("data/**.json") + tracked("indexes/**.json"):
        try:
            json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            err(f"{rel(p)} does not parse: {e}")
    return counts


def check_build_info(counts):
    p = ROOT / "data/BUILD_INFO.json"
    if not p.exists():
        return err("data/BUILD_INFO.json missing")
    info = json.loads(p.read_text())
    for key, f in COUNT_FILES.items():
        want = info.get("counts", {}).get(key)
        if want is not None and f in counts and counts[f] != want:
            err(f"BUILD_INFO {key}={want} but {f} has {counts[f]} lines (rebuild with scripts/build.py)")


def check_against_base(base, counts):
    if subprocess.run(["git", "rev-parse", "--verify", "-q", base], cwd=ROOT, capture_output=True).returncode:
        return warn(f"base ref {base} not found; skipped the line-count comparison")
    version_changed = (git_show(base, "VERSION") or "").strip() != (ROOT / "VERSION").read_text().strip()
    for f, n in counts.items():
        old = git_show(base, f)
        if old is None:
            continue
        before = sum(1 for line in old.splitlines() if line.strip())
        if before and n < before * (1 - MAX_DROP):
            msg = f"{f}: {before} -> {n} lines ({100 * (before - n) / before:.0f}% fewer than {base})"
            (warn if version_changed else err)(msg + (" (VERSION changed, so only a warning)" if version_changed else ""))
    gone = [f for f in subprocess.run(["git", "ls-tree", "-r", "--name-only", base, "data/"], cwd=ROOT,
                                      capture_output=True, text=True).stdout.splitlines()
            if f.endswith(".jsonl") and f not in counts and not f.startswith("data/market/")]
    for f in gone:
        err(f"{f} exists on {base} but was deleted")


def check_market(counts):
    for p in tracked("data/market/*.jsonl"):
        meta = p.with_name(p.name[:-len(".jsonl")] + ".meta.json")
        if not meta.exists():
            err(f"{rel(p)} has no {meta.name}")
            continue
        m = json.loads(meta.read_text())
        if m.get("rows") is not None and m["rows"] != counts.get(rel(p)):
            err(f"{rel(meta)} says {m['rows']} rows, file has {counts.get(rel(p))}")
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            row = json.loads(line)
            v = row.get("divine_value")
            if not row.get("name"):
                warn(f"{rel(p)}:{i} has no name")
            if v is not None and not isinstance(v, (int, float)):
                err(f"{rel(p)}:{i} divine_value is not a number")


def check_docs():
    for p in sorted((ROOT / "docs").rglob("*.md")):
        fm = front_matter(p)
        if fm is None:
            err(f"{rel(p)} has no front matter (--- verified_patch / confidence / sources ---)")
            continue
        for key in ("verified_patch", "confidence", "sources"):
            if not fm.get(key):
                err(f"{rel(p)} front matter lacks {key}")
    for p in sorted((ROOT / "sources/patch-notes").glob("*.md")):
        fm = front_matter(p)
        for key in ("source", "fetched"):
            if not fm or not fm.get(key):
                err(f"{rel(p)} front matter lacks {key}")


def check_claude_md():
    txt = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
    for path in sorted(set(re.findall(r"`((?:docs|data|scripts|indexes|pob|sources|\.claude|\.github)/[^`\s]*)`", txt))):
        if any(c in path for c in "<>*"):
            continue
        if not (ROOT / path).exists():
            err(f"CLAUDE.md names {path}, which does not exist")


def check_scripts():
    for p in sorted((ROOT / "scripts").glob("*.py")):
        try:
            compile(p.read_text(encoding="utf-8"), str(p), "exec")
        except SyntaxError as e:
            err(f"{rel(p)} does not compile: {e}")


def check_synergy():
    sys.path.insert(0, str(ROOT / "scripts"))
    try:
        import synergy
        files = synergy.build(write=False)
    except Exception as e:  # noqa: BLE001
        return err(f"scripts/synergy.py could not build: {e!r}")
    for name, text in files.items():
        p = ROOT / "data" / "synergy" / name
        if not p.exists() or p.read_text(encoding="utf-8") != text:
            err(f"{rel(p)} is stale: run  python3 -I scripts/synergy.py build")
    mech = {m["id"] for m in synergy.load_mechanics()}
    if synergy.CURATED.exists():
        for i, line in enumerate(synergy.CURATED.read_text(encoding="utf-8").splitlines(), 1):
            c = json.loads(line)
            miss = [k for k in ("id", "title", "chain", "how", "source", "patch", "status") if not c.get(k)]
            bad = [p.get("mechanic") for p in c.get("chain") or [] if p.get("mechanic") and p["mechanic"] not in mech]
            if miss or bad:
                err(f"{rel(synergy.CURATED)}:{i}: missing {miss} or unknown mechanic {bad}")


def check_links():
    sys.path.insert(0, str(ROOT / "scripts"))
    try:
        import db
        problems, cov = db.link_report(db.build(":memory:"))
    except Exception as e:  # noqa: BLE001
        return err(f"scripts/db.py could not build the database: {e!r}")
    for sev, desc, n, ex in problems:
        (err if sev == "error" else warn)(f"links: {desc}: {n} (e.g. {'; '.join(map(str, ex[:5]))})")
    for desc, hit, tot in cov:
        print(f"COVER {100 * hit / tot if tot else 0:5.1f}% {hit}/{tot} {desc}")


def main():
    base = None
    if "--base" in sys.argv:
        base = sys.argv[sys.argv.index("--base") + 1]
    counts = line_counts()
    check_build_info(counts)
    if base:
        check_against_base(base, counts)
    check_market(counts)
    check_docs()
    check_claude_md()
    check_scripts()
    check_synergy()
    check_links()
    for w in warnings:
        print("WARN ", w)
    for e in errors:
        print("ERROR", e)
    print(f"check.py: {len(errors)} errors, {len(warnings)} warnings, {len(counts)} data files")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
