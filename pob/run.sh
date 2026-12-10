#!/usr/bin/env bash
# Run a Lua script from pob/ inside Path of Building PoE2 (headless).
# Finds the install from pob/setup.sh, or use POB_DIR (PoB-PoE2 checkout) and LUAJIT (pinned LuaJIT build).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
if [ -z "${POB_DIR:-}" ] || [ -z "${LUAJIT:-}" ]; then
  # pob/setup.sh installs into $POB_HOME (default ~/.poe2-pob); also accept a manual install in $HOME
  for base in "${POB_HOME:-$HOME/.poe2-pob}" "$HOME" /home/user; do
    if [ -d "$base/pathofbuildingcommunity/pathofbuilding-poe2/src" ] && [ -x "$base/luajit-src/src/luajit" ]; then
      POB_DIR="${POB_DIR:-$base/pathofbuildingcommunity/pathofbuilding-poe2}"; LUAJIT="${LUAJIT:-$base/luajit-src/src/luajit}"; break
    fi
  done
fi
[ -n "${POB_DIR:-}" ] || { echo "Path of Building not found: run bash pob/setup.sh (see docs/pob.md)" >&2; exit 1; }
SCRIPT="$HERE/$1"; shift
cd "$POB_DIR/src"
export LUA_PATH="../runtime/lua/?.lua;../runtime/lua/?/init.lua;/usr/local/share/lua/5.1/?.lua;;"
export LUA_CPATH="/usr/local/lib/lua/5.1/?.so;;"
"$LUAJIT" "$SCRIPT" "$@" 2>/dev/null | sed -n "s/^@@//p"
