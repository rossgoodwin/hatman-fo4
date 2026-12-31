#!/usr/bin/env bash
# Rebuilds the scripts, plugin, tests and zips from source on Linux. No Creation Kit, no Fallout 4 install.
#   ./build.sh           scripts, plugin, tests, zips
#   ./build.sh plugin    scripts, plugin and tests only
#   ./build.sh package   zips only
# Models and textures in mod/ are already built. To remake them, run the art/ scripts in this order with bpy, numpy,
# scipy, pillow, scikit-image, cairosvg and etcpak installed, nifly and PyNifly in deps/ and tools/mkfo4.cpp built to build/:
#   svg sdf tex decals tex3 bake ward wbake dds4 exp4 audio
set -euo pipefail
cd "$(dirname "$0")"; export HATMAN_ROOT="$PWD"; PY="${PYTHON:-python3}"
clone() { [ -e "$2" ] || git clone -q --depth 1 "$1" "$2"; }
plugin() {
  mkdir -p deps/samples build; clone https://github.com/Mutagen-Modding/Mutagen.Bethesda.FormKeys deps/formkeys
  # CAPRICA = a Caprica binary; tools/caprica-linux.patch makes nikitalita's port build and exit cleanly on Linux
  if [ -n "${CAPRICA:-}" ]; then rm -f mod/Scripts/*.pex; (cd scripts; "$CAPRICA" --game fallout4 --ignorecwd -r --final -i "$HATMAN_ROOT/tools/papyrus-headers" -f "$HATMAN_ROOT/tools/papyrus-headers/Institute_Papyrus_Flags.flg" -o "$HATMAN_ROOT/mod/Scripts" *.psc </dev/null); fi
  [ -f build/ward.pkl ] || "$PY" art/ward.py >/dev/null
  "$PY" tools/esp.py; "$PY" tools/test.py | tail -1
}
package() {
  rm -rf dist; mkdir -p dist/zip; cargo build -q --release --manifest-path tools/archive/Cargo.toml
  tools/archive/target/release/pack mod dist/zip; cp -r mod/HatMan.esp mod/Seq dist/zip/
  (cd dist/zip && zip -qr9 ../HatMan.zip .); (cd mod && zip -qr9 ../dist/HatMan-loose.zip .); rm -r dist/zip; ls -la dist
}
case "${1:-all}" in all) plugin; package;; *) "$1";; esac
