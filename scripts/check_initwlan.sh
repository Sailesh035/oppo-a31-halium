#!/usr/bin/env bash
G="$HOME/cph2015-build/oppo-a31/vendor/mediatek/kernel_modules/connectivity/wlan/core/gen4m"
echo "=== CHECK WIFI_IP_SET & CONNSYS_DEDICATED_LOG ==="
grep -n -C 4 "WIFI_IP_SET\|CONNSYS_DEDICATED_LOG\|CONNAC_CHIP_IP\|mtk_wcn_wlan_reg" "$G/Makefile" | head -n 45
echo "=== CHECK initWlan ==="
grep -n -A 60 "^static int initWlan" "$G/os/linux/gl_init.c" | head -n 65
echo "=== CHECK glRegisterBus (axi.c) ==="
grep -n -A 50 "int glRegisterBus" "$G/os/linux/hif/axi/axi.c" | head -n 55
