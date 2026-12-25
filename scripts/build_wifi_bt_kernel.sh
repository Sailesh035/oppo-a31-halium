#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="/mnt/c/Users/Unrealmac/source/repos/oppo-a31-halium"
WORK_DIR="$HOME/cph2015-halium"
KERNEL_SRC="$HOME/cph2015-build/oppo-a31/kernel-4.9"
CONN_BASE="$HOME/cph2015-build/oppo-a31/vendor/mediatek/kernel_modules/connectivity"
OUT_DIR="$WORK_DIR/out"
JOBS="$(nproc)"
STOCK_BOOT_IMG="/mnt/c/Users/Unrealmac/Downloads/boot.img"

mkdir -p "$WORK_DIR" "$OUT_DIR"

# 1. Apply Halium skip_initramfs patch if not yet applied
if grep -q "do_skip_initramfs = 1;" "$KERNEL_SRC/init/initramfs.c"; then
    echo "==> Applying 0001-ignore-skip_initramfs.patch"
    patch -p1 -d "$KERNEL_SRC" < "$REPO_DIR/patches/0001-ignore-skip_initramfs.patch"
fi

# 2. GCC 11 wrapper that strips -Werror flags
GCC_WRAP="$WORK_DIR/gcc-wrap.sh"
cat > "$GCC_WRAP" <<'SH'
#!/usr/bin/env bash
args=()
for a in "$@"; do
    case "$a" in
        -Werror|-Werror=*) ;;
        *) args+=("$a") ;;
    esac
done
exec aarch64-linux-gnu-gcc-11 "${args[@]}"
SH
chmod +x "$GCC_WRAP"

HOSTCC_BIN="gcc-11"
KCFLAGS_VAL="-Wno-array-bounds -Wno-packed-not-aligned -Wno-builtin-declaration-mismatch -Wno-address-of-packed-member -Wno-stringop-overflow -Wno-stringop-truncation -Wno-restrict -Wno-maybe-uninitialized -Wno-misleading-indentation -Wno-memset-elt-size -Wno-duplicate-decl-specifier -Wno-switch-unreachable"

export ARCH=arm64
export SUBARCH=arm64
export CROSS_COMPILE=aarch64-linux-gnu-

# 3. Configure kernel (oppo6765_19581_defconfig + halium-op4c7d.config with BT/VHCI!)
sed 's/\r$//' "$REPO_DIR/kernel/halium-op4c7d.config" > "$WORK_DIR/halium-op4c7d.config"
if [ ! -f "$OUT_DIR/.config" ] || [ "${CLEAN_CONFIG:-0}" = "1" ]; then
    echo "==> Configuring kernel with oppo6765_19581_defconfig + halium-op4c7d.config"
    make -C "$KERNEL_SRC" O="$OUT_DIR" HOSTCC="$HOSTCC_BIN" HOSTCFLAGS="-fcommon" oppo6765_19581_defconfig
    "$KERNEL_SRC/scripts/kconfig/merge_config.sh" -m -O "$OUT_DIR" \
        "$OUT_DIR/.config" "$WORK_DIR/halium-op4c7d.config"
    make -C "$KERNEL_SRC" O="$OUT_DIR" HOSTCC="$HOSTCC_BIN" HOSTCFLAGS="-fcommon" olddefconfig
fi

echo "==> Verify BT & VHCI in .config:"
grep -E "^CONFIG_BT(=|_BREDR=|_LE=|_HCIVHCI=|_RFCOMM=)|^CONFIG_MTK_COMBO(=|_CHIP_CONSYS_6765=|_COMM=|_BT=|_WIFI=)|^CONFIG_CFG80211=" "$OUT_DIR/.config"

# 4. Build Image.gz + Module.symvers (all cores!)
echo "==> Building Image.gz + modules with -j$JOBS"
make -C "$KERNEL_SRC" O="$OUT_DIR" -j"$JOBS" \
    TARGET_PRODUCT=full_oppo6765_19581 \
    CC="$GCC_WRAP" HOSTCC="$HOSTCC_BIN" HOSTCFLAGS="-fcommon" KCFLAGS="$KCFLAGS_VAL" \
    DRVGEN_FILE_LIST="" Image.gz modules

# 5. Append exact stock 97,080-byte FDT from stock boot.img
python3 - "$STOCK_BOOT_IMG" "$OUT_DIR/arch/arm64/boot/Image.gz" "$OUT_DIR/arch/arm64/boot/Image.gz-dtb" <<'PY'
import struct, sys
boot_path, img_gz_path, out_path = sys.argv[1:4]
with open(boot_path, "rb") as f:
    hdr = f.read(2048)
    k_size, _, _, _, _, _, _, page_size = struct.unpack_from("<8I", hdr, 8)
    f.seek(page_size)
    k_blob = f.read(k_size)
dtb_off = k_blob.find(b"\xd0\x0d\xfe\xed")
if dtb_off < 0:
    raise SystemExit("ERROR: No appended FDT found in stock boot.img")
dtb = k_blob[dtb_off:]
with open(img_gz_path, "rb") as f:
    img_gz = f.read()
with open(out_path, "wb") as f:
    f.write(img_gz + dtb)
print(f"Appended stock DTB ({len(dtb)} bytes) to Image.gz ({len(img_gz)} bytes) -> {out_path}")
PY

ls -lh "$OUT_DIR/arch/arm64/boot/Image.gz-dtb" "$OUT_DIR/Module.symvers"
echo "KERNEL_BUILD_DONE"
