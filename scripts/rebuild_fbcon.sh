#!/usr/bin/env bash
set -euo pipefail
REPO="/mnt/c/Users/Unrealmac/source/repos/oppo-a31-halium"
KSRC="$HOME/cph2015-build/oppo-a31/kernel-4.9"
OUT="$HOME/cph2015-halium/out"
export ARCH=arm64
export SUBARCH=arm64
export CROSS_COMPILE=aarch64-linux-gnu-
export PATH="$HOME/cph2015-build/local/usr/bin:$PATH"
export LD_LIBRARY_PATH="$HOME/cph2015-build/local/usr/lib/x86_64-linux-gnu:$HOME/cph2015-build/local/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"

make -C "$KSRC" O="$OUT" HOSTCFLAGS=-fcommon oppo6765_19581_defconfig
"$KSRC/scripts/kconfig/merge_config.sh" -m -O "$OUT" "$OUT/.config" "$REPO/kernel/halium-op4c7d.config"
make -C "$KSRC" O="$OUT" HOSTCFLAGS=-fcommon olddefconfig
grep -E '^CONFIG_(FRAMEBUFFER_CONSOLE|VT_HW_CONSOLE_BINDING|FONT_8x16|LOGO)=' "$OUT/.config"
bash "$REPO/scripts/build_halium.sh"
bash "$REPO/scripts/make_debug_initrd.sh"
cp "$HOME/cph2015-halium/halium-boot-debug.img" "$REPO/out/halium-boot-debug.img"
cp "$HOME/cph2015-halium/halium-boot.img" "$REPO/out/halium-boot.img"
