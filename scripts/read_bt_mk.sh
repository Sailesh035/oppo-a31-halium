#!/usr/bin/env bash
BASE="$HOME/cph2015-build/oppo-a31/vendor/mediatek/kernel_modules/connectivity"
echo "=== bt/mt66xx/legacy/Makefile ==="
head -n 60 "$BASE/bt/mt66xx/legacy/Makefile"
echo "=== gen4m CONNAC/6765 ==="
grep -n -C 3 "CONNAC\|6765" "$BASE/wlan/core/gen4m/Makefile" | head -n 40
echo "=== common CONSYS_6765 ==="
grep -n -C 3 "6765\|MODULE_NAME" "$BASE/common/Makefile" | head -n 40
