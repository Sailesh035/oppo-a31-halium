#!/usr/bin/env bash
G="$HOME/cph2015-build/oppo-a31/vendor/mediatek/kernel_modules/connectivity/wlan/core/gen4m"
echo "=== plat/mt6765/plat_priv.c ==="
cat "$G/os/linux/plat/mt6765/plat_priv.c" 2>&1 | head -n 60
echo "=== chips/connac/connac.c match ==="
grep -n -C 2 "6765\|CONNAC\|compatible" "$G/chips/connac/connac.c" "$G/os/linux/hif/axi/axi.c" 2>&1 | head -n 45
echo "=== initWlan / wmt_chrdev_wifi callback ==="
grep -n -C 3 "mtk_wcn_wmt_wlan_reg\|register_wlan\|mtk_wcn_wlan_reg" "$G/os/linux/gl_init.c" "$HOME/cph2015-build/oppo-a31/vendor/mediatek/kernel_modules/connectivity/wlan/adaptor/wmt_cdev_wifi.c" 2>&1 | head -n 40
