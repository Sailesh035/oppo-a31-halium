#!/usr/bin/env bash
G="$HOME/cph2015-build/oppo-a31/vendor/mediatek/kernel_modules/connectivity/wlan/core/gen4m"
echo "=== CHECK MODULE_NAME & CONFIGS IN gen4m/Makefile ==="
sed -n '120,255p' "$G/Makefile" | grep -v "^#" | grep -v "^$" | head -n 75
echo "=== CHECK mtk_axi_probe ==="
sed -n '520,605p' "$G/os/linux/hif/axi/axi.c"
echo "=== CHECK kalSetEmiMpuProtection ==="
grep -rn -A 15 "kalSetEmiMpuProtection(" "$G/os/" | head -n 35
