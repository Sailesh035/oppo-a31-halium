#!/usr/bin/env bash
# Prepare a clean, 5.66 GiB resized Droidian API28 rootfs with pre-installed
# static busybox + oppo-entry.sh (backlight=1200, USB RNDIS telnetd on port 23)
# and convert to Android sparse format using FILL(0) chunks for MediaTek LK.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORK_DIR="${WORK_DIR:-$HOME/cph2015-halium}"
SRC_IMG="$WORK_DIR/droidian_extract/data/rootfs.img"
OUT_RAW="$WORK_DIR/droidian-oppo.img"
OUT_SIMG="$WORK_DIR/droidian-oppo.simg"
BB_BIN="$WORK_DIR/initrd-droidian-root/bin/busybox"

echo "==> Copying rootfs.img -> droidian-oppo.img"
cp --sparse=auto "$SRC_IMG" "$OUT_RAW"

echo "==> Checking and resizing droidian-oppo.img to 5800M (fits 6 GiB mmcblk0p37)"
e2fsck -fy "$OUT_RAW" || true
resize2fs "$OUT_RAW" 5800M

echo "==> Writing /usr/local/sbin/oppo-entry.sh"
cat > "$WORK_DIR/oppo-entry.sh" <<'EOF'
#!/bin/sh
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
echo 1200 > /sys/class/leds/lcd-backlight/brightness 2>/dev/null || true
echo "OPPO_A31_DEBIAN_ENTRY_OK" > /dev/kmsg 2>/dev/null || true
[ -e /dev/tty0 ] && echo "OPPO_A31_DEBIAN_ENTRY_OK" > /dev/tty0 2>/dev/null || true
for i in rndis0 usb0; do
    /usr/local/sbin/busybox ifconfig "$i" 192.168.2.15 netmask 255.255.255.0 up 2>/dev/null && break
done
# Detached telnetd inside real Debian rootfs (guaranteed live on port 23)
/usr/local/sbin/busybox telnetd -p 23 -l /bin/bash 2>/dev/null &
exec /lib/systemd/systemd --log-target=kmsg
EOF

echo "==> Injecting busybox and oppo-entry.sh via debugfs"
debugfs -w "$OUT_RAW" <<DBG
mkdir /usr/local/sbin
rm /usr/local/sbin/busybox
write $BB_BIN /usr/local/sbin/busybox
set_inode_field /usr/local/sbin/busybox mode 0100755
rm /usr/local/sbin/oppo-entry.sh
write $WORK_DIR/oppo-entry.sh /usr/local/sbin/oppo-entry.sh
set_inode_field /usr/local/sbin/oppo-entry.sh mode 0100755
ls -l /usr/local/sbin
DBG

echo "==> Final e2fsck check"
e2fsck -fn "$OUT_RAW"
dumpe2fs -h "$OUT_RAW" 2>/dev/null | grep -E 'Block count|Free blocks|Filesystem state'

echo "==> Converting to Android sparse image with FILL(0) chunks"
python3 "$SCRIPT_DIR/raw2simg.py" "$OUT_RAW" "$OUT_SIMG"
ls -lh "$OUT_SIMG"
