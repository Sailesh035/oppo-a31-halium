#!/usr/bin/env bash
M="$HOME/cph2015-build/oppo-a31/vendor/mediatek/kernel_modules/connectivity/wlan/core/gen4m/Makefile"
grep -n -C 2 "MODULE_NAME\|HIF\|MTK_COMBO_CHIP\|WLAN_CHIP_ID\|CONFIG_MTK_COMBO_WIFI\|CONSYS\|6765" "$M" | head -n 65
echo "=== os/linux/plat ==="
ls "$HOME/cph2015-build/oppo-a31/vendor/mediatek/kernel_modules/connectivity/wlan/core/gen4m/os/linux/plat/"
echo "=== gen4m branches check ==="
grep -rn "WLAN_DRIVER_NAME\|wlan_drv_gen4m" "$HOME/cph2015-build/oppo-a31/vendor/mediatek/kernel_modules/connectivity/wlan/core/gen4m/" | head -n 10 || true
