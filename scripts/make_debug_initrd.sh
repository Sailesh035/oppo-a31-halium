#!/usr/bin/env bash
# Repack the Halium ARM64 initrd with an early USB RNDIS + telnetd debug hook
# so we can connect to 192.168.2.15:23 immediately at initrd boot (before switch_root).
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
WORK_DIR="${WORK_DIR:-$HOME/cph2015-halium}"
SRC_INITRD="${SRC_INITRD:-$WORK_DIR/initrd.img-touch-arm64}"
KERNEL_IMG="${KERNEL_IMG:-$WORK_DIR/out/arch/arm64/boot/Image.gz-dtb}"
STAGE_DIR="$WORK_DIR/initrd-debug-root"
OUT_INITRD="$WORK_DIR/initrd-debug.img"
OUT_BOOT="$WORK_DIR/halium-boot-debug.img"

rm -rf "$STAGE_DIR"
mkdir -p "$STAGE_DIR"
cd "$STAGE_DIR"

# Detect compression (gzip or lz4 or raw cpio)
if gzip -t "$SRC_INITRD" 2>/dev/null; then
    zcat "$SRC_INITRD" | cpio -idmu --quiet
elif command -v lz4 >/dev/null 2>&1 && lz4 -dc "$SRC_INITRD" >/dev/null 2>&1; then
    lz4 -dc "$SRC_INITRD" | cpio -idmu --quiet
else
    cpio -idmu --quiet < "$SRC_INITRD"
fi

# Replace /scripts/panic/telnet with a clean MT6765-safe configfs RNDIS script
# and invoke it early via a tiny /init wrapper (when rdinit_debug=1 is on cmdline).
cat > "$STAGE_DIR/early_debug.sh" <<'EOF'
#!/bin/sh
export PATH=/sbin:/usr/sbin:/bin:/usr/bin
mkdir -p /proc /sys /dev /config /tmp /var/run
mount -t proc proc /proc 2>/dev/null || true
mount -t sysfs sysfs /sys 2>/dev/null || true
mount -t devtmpfs devtmpfs /dev 2>/dev/null || true
mount -t configfs none /config 2>/dev/null || true
mkdir -p /dev/pts
mount -t devpts devpts /dev/pts 2>/dev/null || true

# Clean configfs RNDIS gadget with MS OS Descriptors for Windows auto-detection
G=/config/usb_gadget/g1
if [ -d /config/usb_gadget ]; then
    mkdir -p "$G/strings/0x409"
    echo 0x0525 > "$G/idVendor"
    echo 0xa4a2 > "$G/idProduct"
    echo 0x0200 > "$G/bcdUSB"
    echo 0xEF > "$G/bDeviceClass"
    echo 0x02 > "$G/bDeviceSubClass"
    echo 0x01 > "$G/bDeviceProtocol"
    echo "halium-debug-192.168.2.15" > "$G/strings/0x409/serialnumber"
    echo "OPPO" > "$G/strings/0x409/manufacturer"
    echo "Oppo A31 Halium Debug" > "$G/strings/0x409/product"

    mkdir -p "$G/functions/rndis.usb0"
    # Windows RNDIS compatible IDs
    mkdir -p "$G/functions/rndis.usb0/os_desc/interface.rndis"
    echo RNDIS > "$G/functions/rndis.usb0/os_desc/interface.rndis/compatible_id"
    echo 5162001 > "$G/functions/rndis.usb0/os_desc/interface.rndis/sub_compatible_id"

    mkdir -p "$G/configs/c.1/strings/0x409"
    echo "rndis" > "$G/configs/c.1/strings/0x409/configuration"
    echo 500 > "$G/configs/c.1/MaxPower"
    ln -sf "$G/functions/rndis.usb0" "$G/configs/c.1/"

    echo 1 > "$G/os_desc/use"
    echo 0xcd > "$G/os_desc/b_vendor_code"
    echo MSFT100 > "$G/os_desc/qw_sign"
    ln -sf "$G/configs/c.1" "$G/os_desc/"

    for i in 1 2 3 4 5; do
        UDC="$(ls /sys/class/udc 2>/dev/null | grep -v dummy | head -n 1)"
        [ -n "$UDC" ] && break
        sleep 1
    done
    [ -n "$UDC" ] && echo "$UDC" > "$G/UDC" 2>/tmp/udc_err.txt || true
fi

# Give kernel time to register rndis0 / usb0
sleep 1
IFACE=""
for cand in rndis0 usb0; do
    if /bin/busybox ifconfig "$cand" 192.168.2.15 netmask 255.255.255.0 up 2>/dev/null; then
        IFACE="$cand"
        break
    fi
done

if [ -n "$IFACE" ]; then
    cat > /etc/udhcpd.conf <<DHCP
start 192.168.2.20
end 192.168.2.90
lease_file /tmp/udhcpd.leases
interface $IFACE
option subnet 255.255.255.0
DHCP
    /bin/busybox udhcpd /etc/udhcpd.conf &
fi

# Start telnetd on all interfaces (port 23)
/bin/busybox telnetd -p 23 -l /bin/sh &

# Snapshot early boot info and print directly to screen (/dev/tty0) if fbcon is up
{
    echo "========================================"
    echo "  OPPO A31 HALIUM 9.0 DEBUG INITRD OK   "
    echo "========================================"
    uname -a
    echo "UDC=$(ls /sys/class/udc 2>&1)"
    echo "IFACE=${IFACE:-NONE} IP=192.168.2.15:23"
    [ -f /tmp/udc_err.txt ] && echo "UDC_ERR=$(cat /tmp/udc_err.txt)"
    echo "APPARMOR=$(ls /sys/kernel/security/apparmor 2>&1 | tr '\n' ' ')"
    echo "BY_NAME=$(ls /dev/block/platform/bootdevice/by-name/ 2>&1 | tr '\n' ' ')"
    echo "CMDLINE=$(cat /proc/cmdline)"
} > /tmp/halium_debug_summary.txt 2>&1

if [ -e /dev/tty0 ]; then
    cat /tmp/halium_debug_summary.txt > /dev/tty0 2>/dev/null || true
fi
cat /tmp/halium_debug_summary.txt > /dev/kmsg 2>/dev/null || true

# Keep PID 1 alive so we can connect and inspect dmesg interactively
while true; do
    sleep 30
done
EOF
chmod +x "$STAGE_DIR/early_debug.sh"

find . | cpio -H newc -o --quiet | gzip -9 > "$OUT_INITRD"
echo "Built debug initrd: $OUT_INITRD ($(stat -c%s "$OUT_INITRD") bytes)"

python3 "$SCRIPT_DIR/pack_bootimg.py" \
    --deviceinfo "$REPO_DIR/deviceinfo" \
    --kernel "$KERNEL_IMG" \
    --ramdisk "$OUT_INITRD" \
    --cmdline "bootopt=64S3,32N2,64N2 console=tty0 androidboot.hardware=mt6765 androidboot.selinux=permissive apparmor=1 security=apparmor rdinit=/early_debug.sh" \
    -o "$OUT_BOOT"
ls -lh "$OUT_BOOT"
