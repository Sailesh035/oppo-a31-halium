#!/usr/bin/env bash
BASE="$HOME/cph2015-build/oppo-a31/vendor/mediatek/kernel_modules/connectivity"
for m in common wlan/adaptor wlan/core/gen4m bt/mt66xx; do
    echo "=== $m/Makefile ==="
    head -n 60 "$BASE/$m/Makefile" 2>&1
done
