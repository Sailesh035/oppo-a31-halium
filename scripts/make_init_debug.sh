#!/usr/bin/env bash
# Build a bulletproof minimal RAM initrd for Oppo A31 (MT6765, stock 4.9.117 kernel).
# Replaces /init directly (works even if LK rewrites rdinit=), creates /dev nodes
# without needing CONFIG_DEVTMPFS, pulses vibrator/backlight as physical proof-of-life,
# and brings up USB RNDIS (192.168.2.15:23 telnetd + udhcpd).
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
WORK_DIR="${WORK_DIR:-$HOME/cph2015-halium}"
SRC_INITRD="${SRC_INITRD:-$WORK_DIR/initrd.img-touch-arm64}"
KERNEL_IMG="${KERNEL_IMG:-$WORK_DIR/stock-Image.gz-dtb}"
STAGE_DIR="$WORK_DIR/initrd-v2-root"
OUT_INITRD="$WORK_DIR/initrd-debug-v2.img"
OUT_BOOT="$WORK_DIR/stock-kernel-debug-v2.img"

rm -rf "$STAGE_DIR"
mkdir -p "$STAGE_DIR"
cd "$STAGE_DIR"
zcat "$SRC_INITRD" | cpio -idmu --quiet

# Save original Halium /init for later chaining once USB shell works
if [ -f "$STAGE_DIR/init" ] && [ ! -f "$STAGE_DIR/init.halium" ]; then
    mv "$STAGE_DIR/init" "$STAGE_DIR/init.halium"
fi

cat > "$STAGE_DIR/init" <<'EOF'
#!/bin/sh
export PATH=/sbin:/usr/sbin:/bin:/usr/bin
BB=/bin/busybox

mkdir -p /proc /sys /dev /dev/pts /config /tmp /var/run /etc
$BB mount -t proc proc /proc 2>/dev/null || true
$BB mount -t sysfs sysfs /sys 2>/dev/null || true
$BB mount -t devtmpfs devtmpfs /dev 2>/dev/null || true
$BB mount -t configfs none /config 2>/dev/null || true

# Ensure essential device nodes exist even when CONFIG_DEVTMPFS is off (stock kernel)
[ -e /dev/null ]    || $BB mknod -m 666 /dev/null c 1 3
[ -e /dev/zero ]    || $BB mknod -m 666 /dev/zero c 1 5
[ -e /dev/console ] || $BB mknod -m 600 /dev/console c 5 1
[ -e /dev/kmsg ]    || $BB mknod -m 620 /dev/kmsg c 1 11
[ -e /dev/tty ]     || $BB mknod -m 666 /dev/tty c 5 0
mkdir -p /dev/pts
$BB mount -t devpts devpts /dev/pts 2>/dev/null || true

# Physical proof-of-life: pulse vibrator twice (if exposed) and keep backlight on
vib_pulse() {
    ms="${1:-250}"
    if [ -w /sys/class/timed_output/vibrator/enable ]; then
        echo "$ms" > /sys/class/timed_output/vibrator/enable
    elif [ -w /sys/class/leds/vibrator/duration ]; then
        echo "$ms" > /sys/class/leds/vibrator/duration
        echo 1 > /sys/class/leds/vibrator/activate
    fi
}
vib_pulse 250; $BB sleep 0.4; vib_pulse 250
for bl in /sys/class/leds/lcd-backlight/brightness /sys/class/backlight/*/brightness; do
    [ -w "$bl" ] && echo 200 > "$bl" 2>/dev/null || true
done

echo "OPPO_A31_DEBUG_INIT_START cmdline=$(cat /proc/cmdline)" > /dev/kmsg 2>/dev/null || true

# Bring up USB configfs RNDIS gadget (Windows auto-detect via MS OS descriptors)
G=/config/usb_gadget/g1
UDC=""
if [ -d /config/usb_gadget ]; then
    # Tear down any pre-existing gadget binding
    [ -w "$G/UDC" ] && echo "" > "$G/UDC" 2>/dev/null || true
    mkdir -p "$G/strings/0x409"
    echo 0x0525 > "$G/idVendor"
    echo 0xa4a2 > "$G/idProduct"
    echo 0x0200 > "$G/bcdUSB"
    echo 0xEF > "$G/bDeviceClass"
    echo 0x02 > "$G/bDeviceSubClass"
    echo 0x01 > "$G/bDeviceProtocol"
    echo "oppo-a31-halium-debug" > "$G/strings/0x409/serialnumber"
    echo "OPPO" > "$G/strings/0x409/manufacturer"
    echo "Oppo A31 Linux Debug" > "$G/strings/0x409/product"

    mkdir -p "$G/functions/rndis.usb0"
    mkdir -p "$G/functions/rndis.usb0/os_desc/interface.rndis"
    echo RNDIS > "$G/functions/rndis.usb0/os_desc/interface.rndis/compatible_id"
    echo 5162001 > "$G/functions/rndis.usb0/os_desc/interface.rndis/sub_compatible_id"

    mkdir -p "$G/configs/c.1/strings/0x409"
    echo "rndis" > "$G/configs/c.1/strings/0x409/configuration"
    echo 500 > "$G/configs/c.1/MaxPower"
    ln -sf "$G/functions/rndis.usb0" "$G/configs/c.1/"

    echo 1 > "$G/os_desc/use" 2>/dev/null || true
    echo 0xcd > "$G/os_desc/b_vendor_code" 2>/dev/null || true
    echo MSFT100 > "$G/os_desc/qw_sign" 2>/dev/null || true
    ln -sf "$G/configs/c.1" "$G/os_desc/" 2>/dev/null || true

    for i in 1 2 3 4 5 6 7 8; do
        UDC="$(ls /sys/class/udc 2>/dev/null | grep -v dummy | head -n 1)"
        [ -n "$UDC" ] && break
        $BB sleep 1
    done
    if [ -n "$UDC" ]; then
        echo "$UDC" > "$G/UDC" 2>/tmp/udc_err.txt || true
    fi
fi

# Give gadget driver a moment to create rndis0 / usb0
$BB sleep 2
IFACE=""
for cand in rndis0 usb0; do
    if $BB ifconfig "$cand" 192.168.2.15 netmask 255.255.255.0 up 2>/dev/null; then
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
    $BB udhcpd /etc/udhcpd.conf 2>/dev/null &
    vib_pulse 150; $BB sleep 0.2; vib_pulse 150; $BB sleep 0.2; vib_pulse 150
fi

$BB telnetd -p 23 -l /bin/sh &

# Keep PID 1 alive forever (also save summary for quick telnet inspection)
{
    echo "UDC=${UDC:-NONE}"
    echo "IFACE=${IFACE:-NONE}"
    [ -f /tmp/udc_err.txt ] && echo "UDC_ERR=$(cat /tmp/udc_err.txt)"
    uname -a
    cat /proc/cmdline
    echo "--- pstore ---"
    ls -la /sys/fs/pstore 2>&1 || true
    echo "--- by-name ---"
    ls -la /dev/block/platform/bootdevice/by-name/ 2>&1 || true
} > /tmp/status.txt 2>&1

while true; do
    $BB sleep 30
done
EOF
chmod +x "$STAGE_DIR/init"

find . | cpio -H newc -o --quiet | gzip -9 > "$OUT_INITRD"
echo "Built $OUT_INITRD ($(stat -c%s "$OUT_INITRD") bytes)"

python3 "$SCRIPT_DIR/pack_bootimg.py" \
    --deviceinfo "$REPO_DIR/deviceinfo" \
    --kernel "$KERNEL_IMG" \
    --ramdisk "$OUT_INITRD" \
    --cmdline "bootopt=64S3,32N2,64N2 androidboot.hardware=mt6765 androidboot.selinux=permissive buildvariant=eng" \
    -o "$OUT_BOOT"
ls -lh "$OUT_BOOT"
