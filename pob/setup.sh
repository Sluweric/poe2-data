#!/usr/bin/env bash
# One-time setup of Path of Building PoE2 (headless) on Linux, for scripts/pob.py. See docs/pob.md.
# Installs into $POB_HOME (default ~/.poe2-pob). Needs git, make, a C compiler; uses sudo for apt/luarocks if missing.
# Re-run to update PoB to the latest dev commit (and LuaJIT if PoB's pin changed).
set -euo pipefail
POB_HOME="${POB_HOME:-$HOME/.poe2-pob}"
BRANCH="${POB_BRANCH:-dev}"
mkdir -p "$POB_HOME/pathofbuildingcommunity"
cd "$POB_HOME/pathofbuildingcommunity"

clone_or_pull() {  # url dir
  if [ -d "$2/.git" ]; then git -C "$2" fetch -q origin && git -C "$2" checkout -q "$BRANCH" 2>/dev/null || true; git -C "$2" pull -q --ff-only || true
  else git clone -q --depth 1 -b "$BRANCH" "$1" "$2" 2>/dev/null || git clone -q --depth 1 "$1" "$2"; fi
}
clone_or_pull https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2 pathofbuilding-poe2
BRANCH=master clone_or_pull https://github.com/PathOfBuildingCommunity/PathOfBuilding-SimpleGraphic simplegraphic

# PoB pins its LuaJIT commit in SimpleGraphic's vcpkg port (newest port folder). Distro luajit is too old.
PORT="$(ls -d simplegraphic/vcpkg-ports/ports/luajit/*/ | sort | tail -1)"
REF="$(grep -oE 'REF +[0-9a-f]{40}' "$PORT/portfile.cmake" | awk '{print $2}')"
echo "LuaJIT commit pinned by PoB: $REF"
cd "$POB_HOME"
[ -d luajit-src/.git ] || git clone -q https://github.com/LuaJIT/LuaJIT luajit-src
git -C luajit-src fetch -q origin "$REF" 2>/dev/null || git -C luajit-src fetch -q origin
git -C luajit-src checkout -q "$REF"
make -s -C luajit-src -j"$(nproc)" >/dev/null
echo "Built $POB_HOME/luajit-src/src/luajit"

# lua-utf8 rock (PoB requires it). luarocks builds it against Lua 5.1 headers.
if ! ls /usr/local/lib/lua/5.1/lua-utf8.so >/dev/null 2>&1; then
  # A fresh container has empty apt lists, so update before installing.
  command -v luarocks >/dev/null || { sudo apt-get update -q && sudo apt-get install -y -q luarocks liblua5.1-0-dev; }
  sudo luarocks --lua-version 5.1 install luautf8
fi
cd "$POB_HOME/pathofbuildingcommunity/pathofbuilding-poe2"
echo "PoB $(grep -oiE 'version number="[^"]+"' manifest.xml | head -1) at $(git log -1 --format='%h %cs')"
echo "Test: python3 -I scripts/pob.py nodes Sorceress Frostbolt --top 5"
