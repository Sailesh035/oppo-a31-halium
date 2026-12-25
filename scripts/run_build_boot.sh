#!/usr/bin/env bash
set -euo pipefail
sed 's/\r$//' /mnt/c/Users/Unrealmac/source/repos/oppo-a31-halium/scripts/make_droidian_boot.sh > /tmp/make_droidian_boot.sh
chmod +x /tmp/make_droidian_boot.sh
bash -n /tmp/make_droidian_boot.sh
# Also ensure pack_bootimg.py and deviceinfo are readable from /mnt/c
mkdir -p "$HOME/cph2015-halium/build-scripts"
cp -f /tmp/make_droidian_boot.sh "$HOME/cph2015-halium/build-scripts/make_droidian_boot.sh"
cp -f /mnt/c/Users/Unrealmac/source/repos/oppo-a31-halium/scripts/pack_bootimg.py "$HOME/cph2015-halium/build-scripts/pack_bootimg.py"
sed 's/\r$//' /mnt/c/Users/Unrealmac/source/repos/oppo-a31-halium/deviceinfo > "$HOME/cph2015-halium/deviceinfo"
bash "$HOME/cph2015-halium/build-scripts/make_droidian_boot.sh"
mkdir -p /mnt/c/Users/Unrealmac/source/repos/oppo-a31-halium/out
cp -f "$HOME/cph2015-halium/halium-boot-droidian.img" /mnt/c/Users/Unrealmac/source/repos/oppo-a31-halium/out/halium-boot-droidian.img
ls -lh /mnt/c/Users/Unrealmac/source/repos/oppo-a31-halium/out/halium-boot-droidian.img
