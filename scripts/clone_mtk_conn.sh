#!/usr/bin/env bash
set -euo pipefail
BASE="$HOME/cph2015-build/oppo-a31/vendor/mediatek/kernel_modules/connectivity"
mkdir -p "$BASE/wlan/core" "$BASE/bt"

[ -d "$BASE/common/.git" ] || git clone --depth 1 -b Pie-9-release-POBS \
  https://github.com/MotorolaMobilityLLC/vendor-mediatek-kernel_modules-connectivity-common.git "$BASE/common"

[ -d "$BASE/wlan/adaptor/.git" ] || git clone --depth 1 -b Pie-9-release-POBS \
  https://github.com/MotorolaMobilityLLC/vendor-mediatek-kernel_modules-connectivity-wlan-adaptor.git "$BASE/wlan/adaptor"

[ -d "$BASE/wlan/core/gen4m/.git" ] || git clone --depth 1 -b Pie-9-release-POBS \
  https://github.com/MotorolaMobilityLLC/vendor-mediatek-kernel_modules-connectivity-wlan-core-gen4m.git "$BASE/wlan/core/gen4m"

[ -d "$BASE/bt/mt66xx/.git" ] || git clone --depth 1 -b android-10-release-qof \
  https://github.com/MotorolaMobilityLLC/vendor-mediatek-kernel_modules-connectivity-bt-mt66xx.git "$BASE/bt/mt66xx"

echo "=== CLONED ==="
ls -la "$BASE" "$BASE/wlan" "$BASE/wlan/core" "$BASE/bt"
echo "=== CHECK 6765 SUPPORT ==="
ls "$BASE/common/common_main/platform/" 2>/dev/null | grep 6765 || true
grep -rn "6765" "$BASE/common/Makefile" "$BASE/wlan/adaptor/Makefile" "$BASE/wlan/core/gen4m/Makefile" "$BASE/bt/mt66xx/Makefile" 2>/dev/null | head -n 20 || true
