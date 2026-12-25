#!/usr/bin/env bash
# Pack a Halium 9.0 boot.img that mounts Droidian 101 (mmcblk0p37) + Android vendor/odm/persist
# and stays in a live USB RNDIS root shell (192.168.2.15:23) so we can interactively bring up
# /dev/fb0, phoc/phosh, lxc@android, and openssh-server inside chroot /sysroot.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
WORK_DIR="${WORK_DIR:-$HOME/cph2015-halium}"
SRC_INITRD="${SRC_INITRD:-$WORK_DIR/initrd.img-touch-arm64}"
KERNEL_IMG="${KERNEL_IMG:-$WORK_DIR/out/arch/arm64/boot/Image.gz-dtb}"
STAGE_DIR="$WORK_DIR/initrd-shell-root"
OUT_INITRD="$WORK_DIR/initrd-shell.img"
OUT_BOOT="$WORK_DIR/halium-boot-shell.img"

rm -rf "$STAGE_DIR"
mkdir -p "$STAGE_DIR"
cd "$STAGE_DIR"
zcat "$SRC_INITRD" | cpio -idmu --quiet

cat > "$STAGE_DIR/init" <<'EOF'
#!/bin/sh
export PATH=/sbin:/usr/sbin:/bin:/usr/bin
BB=/bin/busybox

mkdir -p /proc /sys /dev /dev/pts /config /tmp /var/run /etc /sysroot
$BB mount -t proc proc /proc 2>/dev/null || true
$BB mount -t sysfs sysfs /sys 2>/dev/null || true
$BB mount -t devtmpfs devtmpfs /dev 2>/dev/null || true
$BB mount -t configfs none /config 2>/dev/null || true
mkdir -p /sys/kernel/security /dev/pts
$BB mount -t securityfs securityfs /sys/kernel/security 2>/dev/null || true
$BB mount -t devpts devpts /dev/pts 2>/dev/null || true

# Turn on LCD backlight immediately
[ -w /sys/class/leds/lcd-backlight/brightness ] && echo 1200 > /sys/class/leds/lcd-backlight/brightness 2>/dev/null || true

# Bring up USB configfs RNDIS (MS OS descriptors for Windows auto-detect)
G=/config/usb_gadget/g1
if [ -d /config/usb_gadget ]; then
    [ -w "$G/UDC" ] && echo "" > "$G/UDC" 2>/dev/null || true
    mkdir -p "$G/strings/0x409" "$G/functions/rndis.usb0/os_desc/interface.rndis" "$G/configs/c.1/strings/0x409"
    echo 0x0525 > "$G/idVendor"
    echo 0xa4a2 > "$G/idProduct"
    echo 0x0200 > "$G/bcdUSB"
    echo 0xEF > "$G/bDeviceClass"
    echo 0x02 > "$G/bDeviceSubClass"
    echo 0x01 > "$G/bDeviceProtocol"
    echo "droidian-oppo-a31" > "$G/strings/0x409/serialnumber"
    echo "OPPO" > "$G/strings/0x409/manufacturer"
    echo "Oppo A31 Droidian Shell" > "$G/strings/0x409/product"
    echo RNDIS > "$G/functions/rndis.usb0/os_desc/interface.rndis/compatible_id"
    echo 5162001 > "$G/functions/rndis.usb0/os_desc/interface.rndis/sub_compatible_id"
    echo "rndis" > "$G/configs/c.1/strings/0x409/configuration"
    echo 500 > "$G/configs/c.1/MaxPower"
    ln -sf "$G/functions/rndis.usb0" "$G/configs/c.1/" 2>/dev/null || true
    echo 1 > "$G/os_desc/use" 2>/dev/null || true
    echo 0xcd > "$G/os_desc/b_vendor_code" 2>/dev/null || true
    echo MSFT100 > "$G/os_desc/qw_sign" 2>/dev/null || true
    ln -sf "$G/configs/c.1" "$G/os_desc/" 2>/dev/null || true
    for i in 1 2 3 4 5; do
        UDC="$(ls /sys/class/udc 2>/dev/null | grep -v dummy | head -n 1)"
        [ -n "$UDC" ] && break
        $BB sleep 1
    done
    [ -n "$UDC" ] && echo "$UDC" > "$G/UDC" 2>/dev/null || true
    $BB sleep 1
    for cand in rndis0 usb0; do
        if $BB ifconfig "$cand" 192.168.2.15 netmask 255.255.255.0 up 2>/dev/null; then
            echo "start 192.168.2.20" > /etc/udhcpd.conf
            echo "end 192.168.2.90" >> /etc/udhcpd.conf
            echo "lease_file /tmp/udhcpd.leases" >> /etc/udhcpd.conf
            echo "interface $cand" >> /etc/udhcpd.conf
            echo "option subnet 255.255.255.0" >> /etc/udhcpd.conf
            $BB udhcpd /etc/udhcpd.conf 2>/dev/null &
            break
        fi
    done
fi

# Start root telnet shell BEFORE mounting anything else so it is always reachable
$BB telnetd -p 23 -l /bin/sh 2>/dev/null &

# Mount Droidian 101 system (mmcblk0p37) + Android partitions
for i in 1 2 3 4 5 6 7 8 9 10; do
    [ -b /dev/mmcblk0p37 ] && break
    $BB sleep 1
done

mkdir -p /dev/block/platform/bootdevice/by-name /dev/block/by-name
for pair in "16:persist" "35:odm" "36:vendor" "37:system" "38:vbmeta" "39:cache" "40:userdata"; do
    num="${pair%%:*}"; name="${pair#*:}"
    if [ -b "/dev/mmcblk0p$num" ]; then
        ln -sf "/dev/mmcblk0p$num" "/dev/block/platform/bootdevice/by-name/$name"
        ln -sf "/dev/mmcblk0p$num" "/dev/block/by-name/$name"
    fi
done

$BB mount -t ext4 -o rw,noatime /dev/mmcblk0p37 /sysroot 2>/tmp/mount_err.txt || true
mkdir -p /sysroot/android/vendor /sysroot/android/odm /sysroot/android/cache /sysroot/android/persist /sysroot/android/data
[ -b /dev/mmcblk0p36 ] && $BB mount -t ext4 -o ro /dev/mmcblk0p36 /sysroot/android/vendor 2>/dev/null || true
[ -b /dev/mmcblk0p35 ] && $BB mount -t ext4 -o ro /dev/mmcblk0p35 /sysroot/android/odm 2>/dev/null || true
[ -b /dev/mmcblk0p39 ] && $BB mount -t ext4 -o rw /dev/mmcblk0p39 /sysroot/android/cache 2>/dev/null || true
[ -b /dev/mmcblk0p16 ] && $BB mount -t ext4 -o rw /dev/mmcblk0p16 /sysroot/android/persist 2>/dev/null || true
$BB mount -t tmpfs -o size=256M tmpfs /sysroot/android/data 2>/dev/null || true

# Bind pseudo-filesystems so chroot /sysroot works immediately
for fs in proc sys dev dev/pts; do
    mkdir -p "/sysroot/$fs"
    $BB mount --bind "/$fs" "/sysroot/$fs" 2>/dev/null || true
done

# Print visible banner to phone screen
if [ -e /dev/tty0 ]; then
    {
        echo ""
        echo "========================================="
        echo "  OPPO A31 (MT6765) - DROIDIAN 101 LIVE  "
        echo "========================================="
        uname -a
        echo "USB RNDIS: 192.168.2.15:23"
        $BB df -h /sysroot 2>&1
        [ -s /tmp/mount_err.txt ] && echo "ERR: $(cat /tmp/mount_err.txt)"
    } > /dev/tty0 2>/dev/null || true
fi

while true; do $BB sleep 30; done
EOF
chmod +x "$STAGE_DIR/init"

find . | cpio -H newc -o --quiet | gzip -9 > "$OUT_INITRD"
echo "Built $OUT_INITRD ($(stat -c%s "$OUT_INITRD") bytes)"

python3 "$SCRIPT_DIR/pack_bootimg.py" \
    --deviceinfo "$REPO_DIR/deviceinfo" \
    --kernel "$KERNEL_IMG" \
    --ramdisk "$OUT_INITRD" \
    --cmdline "bootopt=64S3,32N2,64N2 console=tty0 androidboot.hardware=mt6765 androidboot.selinux=permissive apparmor=1 security=apparmor" \
    -o "$OUT_BOOT"
ls -lh "$OUT_BOOT"
