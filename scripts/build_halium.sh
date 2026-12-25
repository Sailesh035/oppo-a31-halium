#!/usr/bin/env bash
# Build Halium 9.0 kernel (Image.gz-dtb) and halium-boot.img for Oppo A31 (2020) oppo6765_19581.
# Designed for WSL2 (AndroidBuild) where ~/cph2015-build/oppo-a31/kernel-4.9 already exists,
# or any Ubuntu 20.04/22.04 host (clones oppo-source/A31 automatically if missing).
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
WORK_DIR="${WORK_DIR:-$HOME/cph2015-halium}"
KERNEL_SRC="${KERNEL_SRC:-$HOME/cph2015-build/oppo-a31/kernel-4.9}"
OUT_DIR="${OUT_DIR:-$WORK_DIR/out}"
JOBS="${JOBS:-$(nproc)}"

# Use preinstalled local aarch64 GCC 11.2.0 if present
if [ -d "$HOME/cph2015-build/local/usr/bin" ]; then
    export PATH="$HOME/cph2015-build/local/usr/bin:$PATH"
    export LD_LIBRARY_PATH="$HOME/cph2015-build/local/usr/lib/x86_64-linux-gnu:$HOME/cph2015-build/local/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
fi

# shellcheck disable=SC1091
source "$REPO_DIR/deviceinfo"

mkdir -p "$WORK_DIR" "$OUT_DIR"

if [ ! -d "$KERNEL_SRC" ]; then
    echo "==> Cloning kernel source: $deviceinfo_kernel_source"
    mkdir -p "$(dirname "$KERNEL_SRC")"
    git clone --depth 1 -b "$deviceinfo_kernel_source_branch" "$deviceinfo_kernel_source" "$KERNEL_SRC"
fi

if [ ! -d "$WORK_DIR/halium-boot" ]; then
    echo "==> Cloning Halium/halium-boot (halium-9.0)"
    git clone --depth 1 -b halium-9.0 https://github.com/Halium/halium-boot.git "$WORK_DIR/halium-boot"
fi

export ARCH=arm64
export SUBARCH=arm64
export CROSS_COMPILE="${CROSS_COMPILE:-aarch64-linux-gnu-}"

if [ ! -f "$OUT_DIR/.config" ] || [ "${CLEAN_CONFIG:-0}" = "1" ]; then
    echo "==> Configuring kernel: oppo6765_19581_defconfig + halium-op4c7d.config"
    make -C "$KERNEL_SRC" O="$OUT_DIR" HOSTCFLAGS="-fcommon" oppo6765_19581_defconfig
    "$KERNEL_SRC/scripts/kconfig/merge_config.sh" -m -O "$OUT_DIR" \
        "$OUT_DIR/.config" "$REPO_DIR/kernel/halium-op4c7d.config"
    make -C "$KERNEL_SRC" O="$OUT_DIR" HOSTCFLAGS="-fcommon" olddefconfig
fi

if [ -x "$WORK_DIR/halium-boot/check-kernel-config" ]; then
    echo "==> Checking kernel config against Halium 9.0 requirements"
    "$WORK_DIR/halium-boot/check-kernel-config" "$OUT_DIR/.config" || true
fi

KERNEL_IMG="$OUT_DIR/arch/arm64/boot/$deviceinfo_kernel_image_name"
STOCK_BOOT_IMG="${STOCK_BOOT_IMG:-/mnt/c/Users/Unrealmac/Downloads/boot.img}"

# Wrapper around aarch64-linux-gnu-gcc that strips -Werror flags injected by
# legacy MediaTek 4.9 Makefiles when building with GCC 11+.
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
exec aarch64-linux-gnu-gcc "${args[@]}"
SH
chmod +x "$GCC_WRAP"

KCFLAGS_VAL="${KCFLAGS:--Wno-array-bounds -Wno-packed-not-aligned -Wno-builtin-declaration-mismatch -Wno-address-of-packed-member -Wno-stringop-overflow -Wno-stringop-truncation -Wno-restrict -Wno-maybe-uninitialized -Wno-misleading-indentation -Wno-memset-elt-size -Wno-duplicate-decl-specifier -Wno-switch-unreachable}"

if command -v python2 >/dev/null 2>&1; then
    echo "==> Compiling $deviceinfo_kernel_image_name with -j$JOBS"
    make -C "$KERNEL_SRC" O="$OUT_DIR" -j"$JOBS" \
        TARGET_PRODUCT=full_oppo6765_19581 \
        CC="$GCC_WRAP" HOSTCFLAGS="-fcommon" KCFLAGS="$KCFLAGS_VAL" \
        "$deviceinfo_kernel_image_name"
else
    echo "==> python2 not found; compiling Image.gz with DRVGEN_FILE_LIST= and appending stock DTB"
    make -C "$KERNEL_SRC" O="$OUT_DIR" -j"$JOBS" \
        TARGET_PRODUCT=full_oppo6765_19581 \
        CC="$GCC_WRAP" HOSTCFLAGS="-fcommon" KCFLAGS="$KCFLAGS_VAL" \
        DRVGEN_FILE_LIST="" Image.gz
    if [ ! -f "$STOCK_BOOT_IMG" ]; then
        echo "ERROR: STOCK_BOOT_IMG not found at $STOCK_BOOT_IMG (needed for stock mt6765 DTB)" >&2
        exit 1
    fi
    python3 - "$STOCK_BOOT_IMG" "$OUT_DIR/arch/arm64/boot/Image.gz" "$KERNEL_IMG" <<'PY'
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
fi
if [ ! -f "$KERNEL_IMG" ]; then
    echo "ERROR: Expected kernel image not found at $KERNEL_IMG" >&2
    exit 1
fi
echo "==> Built: $KERNEL_IMG ($(stat -c%s "$KERNEL_IMG") bytes)"

# Package halium-boot.img if initrd.img is available
INITRD="${INITRD:-$WORK_DIR/initrd.img-touch-arm64}"
if [ -f "$INITRD" ]; then
    echo "==> Packing $WORK_DIR/halium-boot.img using pack_bootimg.py"
    python3 "$SCRIPT_DIR/pack_bootimg.py" \
        --deviceinfo "$REPO_DIR/deviceinfo" \
        --kernel "$KERNEL_IMG" \
        --ramdisk "$INITRD" \
        -o "$WORK_DIR/halium-boot.img"
    ls -lh "$WORK_DIR/halium-boot.img"
else
    echo "NOTE: Initrd not found at $INITRD (skipping halium-boot.img packing)."
fi
