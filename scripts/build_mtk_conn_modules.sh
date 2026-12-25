#!/usr/bin/env bash
set -euo pipefail

TOP="$HOME/cph2015-build/oppo-a31"
KERNEL_SRC="$TOP/kernel-4.9"
OUT_DIR="$HOME/cph2015-halium/out"
BASE="$TOP/vendor/mediatek/kernel_modules/connectivity"
GCC_WRAP="$HOME/cph2015-halium/gcc-wrap.sh"
HOSTCC_BIN="gcc-11"
JOBS="$(nproc)"
KCFLAGS_VAL="-mstrict-align -Wno-array-bounds -Wno-packed-not-aligned -Wno-builtin-declaration-mismatch -Wno-address-of-packed-member -Wno-stringop-overflow -Wno-stringop-truncation -Wno-restrict -Wno-maybe-uninitialized -Wno-misleading-indentation -Wno-memset-elt-size -Wno-duplicate-decl-specifier -Wno-switch-unreachable -Wno-format-truncation -Wno-implicit-fallthrough -Wno-cast-function-type -Wno-int-in-bool-context"

export ARCH=arm64
export SUBARCH=arm64
export CROSS_COMPILE=aarch64-linux-gnu-
export TOP
export MTK_PLATFORM=mt6765
export KERNEL_OUT="$OUT_DIR"
export AUTOCONF_H="$OUT_DIR/include/generated/autoconf.h"

MOD_OUT="$HOME/cph2015-halium/mtk-modules"
mkdir -p "$MOD_OUT"

COMMON_ARGS=(
    -C "$OUT_DIR"
    -j"$JOBS"
    ARCH=arm64
    CROSS_COMPILE=aarch64-linux-gnu-
    CC="$GCC_WRAP"
    HOSTCC="$HOSTCC_BIN"
    HOSTCFLAGS="-fcommon"
    KCFLAGS="$KCFLAGS_VAL"
    TOP="$TOP"
    MTK_PLATFORM=mt6765
    KERNEL_OUT="$OUT_DIR"
    AUTOCONF_H="$OUT_DIR/include/generated/autoconf.h"
    KBUILD_MODPOST_FAIL_ON_WARNINGS=n
    TARGET_PRODUCT=full_oppo6765_19581
    CONFIG_MTK_COMBO=y
    CONFIG_MTK_COMBO_CHIP='"CONSYS_6765"'
    CONFIG_MTK_COMBO_CHIP_CONSYS_6765=y
    CONFIG_MTK_COMBO_BT=y
    CONFIG_MTK_COMBO_WIFI=y
    CONFIG_MTK_COMBO_GPS=y
    CONFIG_MTK_CONN_LTE_IDC_SUPPORT=y
)

echo "=== 1. Building wmt_drv.ko ==="
make "${COMMON_ARGS[@]}" M="$BASE/common" modules
cp -f "$BASE/common/wmt_drv.ko" "$MOD_OUT/"

echo "=== 2. Building wmt_chrdev_wifi.ko ==="
make "${COMMON_ARGS[@]}" M="$BASE/wlan/adaptor" \
    KBUILD_EXTRA_SYMBOLS="$BASE/common/Module.symvers" modules
cp -f "$BASE/wlan/adaptor/wmt_chrdev_wifi.ko" "$MOD_OUT/"

echo "=== 3. Building wlan_drv_gen4m.ko (wlan_6765_axi.ko) ==="
make "${COMMON_ARGS[@]}" M="$BASE/wlan/core/gen4m" \
    MTK_COMBO_CHIP=CONNAC \
    WLAN_CHIP_ID=6765 \
    CONFIG_MTK_COMBO_WIFI_HIF=axi \
    MTK_ANDROID_WMT=y \
    KBUILD_EXTRA_SYMBOLS="$BASE/common/Module.symvers $BASE/wlan/adaptor/Module.symvers" modules
cp -f "$BASE/wlan/core/gen4m/wlan_6765_axi.ko" "$MOD_OUT/wlan_drv_gen4m.ko"

echo "=== 4. Building bt_drv.ko ==="
make "${COMMON_ARGS[@]}" M="$BASE/bt/mt66xx/legacy" \
    KBUILD_EXTRA_SYMBOLS="$BASE/common/Module.symvers" modules
cp -f "$BASE/bt/mt66xx/legacy/bt_drv.ko" "$MOD_OUT/"

echo "=== DONE: BUILT MODULES ==="
ls -lh "$MOD_OUT/"
