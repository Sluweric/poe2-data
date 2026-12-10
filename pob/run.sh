#!/usr/bin/env bash
# Run a Lua script from pob/ inside Path of Building PoE2 (headless).
# Needs: POB_DIR (PoB-PoE2 checkout, default ~/pathofbuildingcommunity/pathofbuilding-poe2)
#        LUAJIT (LuaJIT built from PoB's pinned commit, default ~/luajit-src/src/luajit). See docs/pob.md.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
POB_DIR="${POB_DIR:-$HOME/pathofbuildingcommunity/pathofbuilding-poe2}"
LUAJIT="${LUAJIT:-$HOME/luajit-src/src/luajit}"
SCRIPT="$HERE/$1"; shift
cd "$POB_DIR/src"
export LUA_PATH="../runtime/lua/?.lua;../runtime/lua/?/init.lua;/usr/local/share/lua/5.1/?.lua;;"
export LUA_CPATH="/usr/local/lib/lua/5.1/?.so;;"
"$LUAJIT" "$SCRIPT" "$@" 2>/dev/null | sed -n "s/^@@//p"
