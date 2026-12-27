#!/usr/bin/env bash
# Pack a Halium 9.0 boot.img that boots Droidian rootfs from the static 6 GiB
# `system` partition (`mmcblk0p37`) mounted read-only with a writable tmpfs
# overlay (because Oppo A31 `lk` enables eMMC power-on write protection on
# `boot` and `system`). Applies ALL verified Halium/MT6765 fixes into the
# overlay before handing off PID 1 to systemd.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
WORK_DIR="${WORK_DIR:-$HOME/cph2015-halium}"
SRC_INITRD="${SRC_INITRD:-$WORK_DIR/initrd.img-touch-arm64}"
KERNEL_IMG="${KERNEL_IMG:-$WORK_DIR/out/arch/arm64/boot/Image.gz-dtb}"
STAGE_DIR="$WORK_DIR/initrd-droidian-root"
OUT_INITRD="$WORK_DIR/initrd-droidian.img"
OUT_BOOT="$WORK_DIR/halium-boot-droidian.img"

[ -f "$OUT_BOOT" ] && cp -f "$OUT_BOOT" "${OUT_BOOT}.bak"

rm -rf "$STAGE_DIR"
mkdir -p "$STAGE_DIR"
cd "$STAGE_DIR"
zcat "$SRC_INITRD" | cpio -idmu --quiet

mv "$STAGE_DIR/init" "$STAGE_DIR/init.halium" 2>/dev/null || true

cat > "$STAGE_DIR/init" <<'EOF'
#!/bin/sh
export PATH=/sbin:/usr/sbin:/bin:/usr/bin
BB=/bin/busybox

mkdir -p /proc /sys /dev /dev/pts /config /tmp /var/run /etc /lower /overlay /sysroot
$BB mount -t proc proc /proc 2>/dev/null || true
$BB mount -t sysfs sysfs /sys 2>/dev/null || true
$BB mount -t devtmpfs devtmpfs /dev 2>/dev/null || true
$BB mount -t configfs none /config 2>/dev/null || true
mkdir -p /sys/kernel/security /dev/pts
$BB mount -t securityfs securityfs /sys/kernel/security 2>/dev/null || true
$BB mount -t devpts devpts /dev/pts 2>/dev/null || true

# Turn on LCD backlight so fbcon / Phosh output is visible immediately
[ -w /sys/class/leds/lcd-backlight/brightness ] && echo 1500 > /sys/class/leds/lcd-backlight/brightness 2>/dev/null || true

# Bring up USB configfs RNDIS early so telnet shell is available even if display fails
G=/config/usb_gadget/g1
setup_usb() {
    [ -d /config/usb_gadget ] || return 0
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
    echo "Oppo A31 Droidian" > "$G/strings/0x409/product"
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
    if [ "${1:-}" = "with-telnet" ]; then
        $BB telnetd -p 23 -l /bin/sh 2>/dev/null &
    fi
}

rescue() {
    echo "DROIDIAN_INIT_ERROR: $1" > /dev/kmsg 2>/dev/null || true
    [ -e /dev/tty0 ] && echo "DROIDIAN_INIT_ERROR: $1" > /dev/tty0 2>/dev/null || true
    setup_usb with-telnet
    while true; do $BB sleep 30; done
}

# Wait up to 15s for the static system block device (verified: mmcblk0p37 = 6 GiB system)
SYSPART=""
for i in $(seq 1 15); do
    for cand in \
        /dev/mmcblk0p37 \
        /dev/block/platform/bootdevice/by-name/system \
        /dev/block/by-name/system; do
        if [ -b "$cand" ]; then
            SYSPART="$cand"
            break 2
        fi
    done
    $BB sleep 1
done

[ -n "$SYSPART" ] || rescue "system block device not found"

# Mount mmcblk0p37 read-only (eMMC power-on WP) and layer a persistent ext4 overlay
# from mmcblk0p40 (userdata, ~101 GiB free) on top; fallback to 1.5 GiB tmpfs if needed.
$BB mount -t ext4 -o ro,noatime "$SYSPART" /lower || rescue "failed to mount $SYSPART ro"
mkdir -p /userdata
OVERLAY_OK=0
if [ -b /dev/mmcblk0p40 ] && $BB mount -t ext4 -o rw,noatime /dev/mmcblk0p40 /userdata 2>/dev/null; then
    mkdir -p /userdata/droidian-overlay/upper /userdata/droidian-overlay/work
    if $BB mount -t overlay -o lowerdir=/lower,upperdir=/userdata/droidian-overlay/upper,workdir=/userdata/droidian-overlay/work overlay /sysroot 2>/dev/null; then
        echo "DROIDIAN_USERDATA_OVERLAY_OK" > /dev/kmsg 2>/dev/null || true
        OVERLAY_OK=1
    else
        echo "DROIDIAN_USERDATA_OVERLAY_FAILED_FALLBACK_TMPFS" > /dev/kmsg 2>/dev/null || true
        $BB umount /userdata 2>/dev/null || true
    fi
fi
if [ "$OVERLAY_OK" -eq 0 ]; then
    if $BB mount -t tmpfs -o size=1536M,mode=0755 tmpfs /overlay 2>/dev/null; then
        mkdir -p /overlay/upper /overlay/work
        if $BB mount -t overlay -o lowerdir=/lower,upperdir=/overlay/upper,workdir=/overlay/work overlay /sysroot 2>/dev/null; then
            echo "DROIDIAN_TMPFS_OVERLAY_OK" > /dev/kmsg 2>/dev/null || true
        else
            echo "DROIDIAN_OVERLAY_FAILED_FALLBACK_RO" > /dev/kmsg 2>/dev/null || true
            $BB mount --move /lower /sysroot || rescue "fallback move failed"
        fi
    else
        $BB mount --move /lower /sysroot || rescue "tmpfs fallback move failed"
    fi
fi

[ -x /sysroot/sbin/init ] || [ -L /sysroot/sbin/init ] || rescue "/sbin/init missing in $SYSPART"

# Create Android-style by-name symlinks so Halium/LXC finds partitions cleanly
mkdir -p /dev/block/platform/bootdevice/by-name /dev/block/by-name
link_part() {
    dev="$1"; name="$2"
    if [ -b "$dev" ]; then
        ln -sf "$dev" "/dev/block/platform/bootdevice/by-name/$name"
        ln -sf "$dev" "/dev/block/by-name/$name"
    fi
}
link_part /dev/mmcblk0p16 persist
link_part /dev/mmcblk0p35 odm
link_part /dev/mmcblk0p36 vendor
link_part /dev/mmcblk0p37 system
link_part /dev/mmcblk0p38 vbmeta
link_part /dev/mmcblk0p39 cache
link_part /dev/mmcblk0p40 userdata

# Mount Android partitions under /android/ (Droidian symlinks /vendor -> /android/vendor, etc.)
mkdir -p /sysroot/android/vendor /sysroot/android/odm /sysroot/android/cache /sysroot/android/persist /sysroot/android/data /sysroot/android/metadata /sysroot/android/system
[ -b /dev/mmcblk0p36 ] && $BB mount -t ext4 -o ro /dev/mmcblk0p36 /sysroot/android/vendor 2>/dev/null || true
[ -b /dev/mmcblk0p35 ] && $BB mount -t ext4 -o ro /dev/mmcblk0p35 /sysroot/android/odm 2>/dev/null || true
[ -b /dev/mmcblk0p39 ] && $BB mount -t ext4 -o rw /dev/mmcblk0p39 /sysroot/android/cache 2>/dev/null || true
[ -b /dev/mmcblk0p16 ] && $BB mount -t ext4 -o rw /dev/mmcblk0p16 /sysroot/android/persist 2>/dev/null || true
$BB mount -t tmpfs -o size=256M tmpfs /sysroot/android/data 2>/dev/null || true

# Symlink Android vendor firmware (including PowerVR rgx.fw) into /lib/firmware
mkdir -p /sysroot/lib/firmware
for fw in /sysroot/android/vendor/firmware/*; do
    [ -e "$fw" ] || continue
    bn="$($BB basename "$fw")"
    ln -sf "/android/vendor/firmware/$bn" "/sysroot/lib/firmware/$bn"
done

# Install matching MediaTek Wi-Fi/BT kernel modules built with this kernel
if [ -d /lib/modules/oppo ]; then
    mkdir -p /sysroot/lib/modules/oppo
    for ko in /lib/modules/oppo/*.ko; do
        [ -f "$ko" ] || continue
        cp -f "$ko" /sysroot/lib/modules/oppo/
    done
fi

# Ensure udev sets 0666 on binder/hwbinder/vndbinder/ion/pvr_sync/dri/fb0/mtk_* and 0660 on wmt/stp nodes
mkdir -p /sysroot/etc/udev/rules.d
cat > /sysroot/etc/udev/rules.d/99-oppo-halium.rules <<'UDEV'
KERNEL=="binder|hwbinder|vndbinder|anbox-binder|anbox-hwbinder|anbox-vndbinder|ashmem|ion|pvr_sync", MODE="0666"
SUBSYSTEM=="drm", MODE="0666"
KERNEL=="fb0|mtk_disp_mgr|mtk_cmdq|mtk_mdp|mtk_smi|mtk_jpeg|mtk_sched|mtk_rrc|mtk_sync", MODE="0666"
KERNEL=="wmtdetect|stpwmt|wmtWifi|stpbt", MODE="0666"
UDEV

# Fix touchpanel ABS axis min==max==0 so libinput accepts /dev/input/event*
mkdir -p /sysroot/usr/local/sbin
cat > /sysroot/usr/local/sbin/oppo-fix-touch.py <<'TOUCHPY'
#!/usr/bin/env python3
import fcntl, glob, os, struct

for path in sorted(glob.glob("/dev/input/event*")):
    try:
        fd = os.open(path, os.O_RDWR)
    except OSError:
        continue
    try:
        name = fcntl.ioctl(fd, 0x80404506, bytes(64)).split(b"\x00", 1)[0]
        if name != b"touchpanel":
            continue
        bits = struct.unpack("<Q", fcntl.ioctl(fd, 0x80084523, bytes(8)))[0]
        for code in range(64):
            if not (bits & (1 << code)):
                continue
            val, mn, mx, fuzz, flat, res = struct.unpack("iiiiii", fcntl.ioctl(fd, 0x80184540 + code, bytes(24)))
            if mn == mx:
                fcntl.ioctl(fd, 0x401845c0 + code, struct.pack("iiiiii", val, mn, 255, fuzz, flat, res))
            elif code in (0x35, 0x36) and res == 0:
                fcntl.ioctl(fd, 0x401845c0 + code, struct.pack("iiiiii", val, mn, mx, fuzz, flat, 11))
    except OSError:
        pass
    finally:
        os.close(fd)
TOUCHPY
chmod 755 /sysroot/usr/local/sbin/oppo-fix-touch.py

# Patch Android 9 libhwbinder/libhidltransport into /run (avoids 547 MiB image copy-up)
# Disables TXN_SECURITY_CTX so hwservicemanager works without SELinux (-EOPNOTSUPP -95)
cat > /sysroot/usr/local/sbin/oppo-patch-hwbinder.py <<'HWBPY'
#!/usr/bin/env python3
import pathlib, struct

STUB = bytes.fromhex("e0031f2ac0035fd6")  # mov w0, wzr; ret

src1 = pathlib.Path("/var/lib/lxc/android/rootfs/system/lib64/libhwbinder.so")
dst1 = pathlib.Path("/run/libhwbinder.so.patched")
if src1.exists() and not dst1.exists():
    b = bytearray(src1.read_bytes())
    if (
        b[0x1090c:0x10910] == bytes.fromhex("08400091")
        and b[0x10930:0x10934] == bytes.fromhex("f70f1cf8")
        and struct.unpack_from("<II", b, 0x1d5c8 + 31 * 4) == (0x528c41a1, 0x72a80301)
    ):
        b[0x1090c:0x1090c+8] = STUB
        b[0x10930:0x10930+8] = STUB
        struct.pack_into("<II", b, 0x1d5c8 + 31 * 4, 0x528c40e1, 0x72a80081)
        for o in range(0x16b98, 0x16b98 + 328, 4):
            if struct.unpack_from("<I", b, o)[0] == 0x52832009:
                struct.pack_into("<I", b, o, 0x52812009)
        dst1.write_bytes(b)
        dst1.chmod(0o644)

src2 = pathlib.Path("/var/lib/lxc/android/rootfs/system/lib64/libhidltransport.so")
dst2 = pathlib.Path("/run/libhidltransport.so.patched")
if src2.exists() and not dst2.exists():
    b2 = bytearray(src2.read_bytes())
    if b2[0x1fbb4:0x1fbb8] == bytes.fromhex("ff0302d1"):
        b2[0x1fbb4:0x1fbb4+8] = STUB
        dst2.write_bytes(b2)
        dst2.chmod(0o644)
HWBPY
chmod 755 /sysroot/usr/local/sbin/oppo-patch-hwbinder.py

# Fix mount-android to prevent shared mount propagation explosion, bind /android/system,
# and bind-mount patched libhwbinder/libhidltransport before lxc@android starts
mkdir -p /sysroot/usr/lib/lxc-android
cat > /sysroot/usr/lib/lxc-android/mount-android <<'MNT'
#!/bin/sh
mkdir -p /dev/cpuset
mountpoint -q /dev/cpuset || mount none /dev/cpuset -t cpuset -o nodev,noexec,nosuid

mount --make-rprivate /android 2>/dev/null || true

if ! mountpoint -q /var/lib/lxc/android/rootfs/vendor; then
    BIND_MOUNT_PATH="/var/lib/lxc/android/rootfs" /usr/sbin/mount-android.sh
fi

mkdir -p /android/system
if ! mountpoint -q /android/system; then
    mount --bind /var/lib/lxc/android/rootfs/system /android/system 2>/dev/null || true
    mount --make-private /android/system 2>/dev/null || true
fi

# Patch & bind-mount libhwbinder/libhidltransport to avoid SELinux-disabled -95 error
/usr/bin/python3 /usr/local/sbin/oppo-patch-hwbinder.py 2>/dev/null || true
if [ -f /run/libhwbinder.so.patched ]; then
    mountpoint -q /var/lib/lxc/android/rootfs/system/lib64/libhwbinder.so || \
        mount --bind /run/libhwbinder.so.patched /var/lib/lxc/android/rootfs/system/lib64/libhwbinder.so 2>/dev/null || true
fi
if [ -f /run/libhidltransport.so.patched ]; then
    mountpoint -q /var/lib/lxc/android/rootfs/system/lib64/libhidltransport.so || \
        mount --bind /run/libhidltransport.so.patched /var/lib/lxc/android/rootfs/system/lib64/libhidltransport.so 2>/dev/null || true
fi

# Ensure vendor firmware symlinks and Halium/MTK device node permissions are ready
mkdir -p /lib/firmware
for fw in /android/vendor/firmware/*; do
    [ -e "$fw" ] || continue
    bn="$(basename "$fw")"
    [ -e "/lib/firmware/$bn" ] || ln -sf "/android/vendor/firmware/$bn" "/lib/firmware/$bn"
done
chmod 666 /dev/binder /dev/hwbinder /dev/vndbinder /dev/anbox-binder /dev/anbox-hwbinder /dev/anbox-vndbinder /dev/ashmem /dev/ion /dev/pvr_sync /dev/dri/* /dev/fb0 /dev/mtk_* 2>/dev/null || true
/usr/bin/python3 /usr/local/sbin/oppo-fix-touch.py 2>/dev/null || true
# NOTE: MTK connectivity .ko modules are staged in /lib/modules/oppo/ for safe interactive testing first
MNT
chmod 755 /sysroot/usr/lib/lxc-android/mount-android

# Remove /dev/binderfs mount entry (kernel 4.9 uses static binder nodes)
if [ -f /sysroot/var/lib/lxc/android/config ]; then
    $BB sed -i '/binderfs/d' /sysroot/var/lib/lxc/android/config
fi

# Clear stale read-only properties/sockets before Android init starts
if [ -f /sysroot/var/lib/lxc/android/pre-start.sh ]; then
    if ! $BB grep -q 'rm -rf /dev/__properties__' /sysroot/var/lib/lxc/android/pre-start.sh; then
        $BB sed -i '/# Halium 9/a \    rm -rf /dev/__properties__/* /dev/socket/* 2>/dev/null || true' /sysroot/var/lib/lxc/android/pre-start.sh
    fi
fi

# Phosh display scale = 2 (720x1600 -> 360x800 logical)
if [ -f /sysroot/usr/share/phosh/phoc.ini ]; then
    $BB sed -i 's/^scale = 3$/scale = 2/' /sysroot/usr/share/phosh/phoc.ini
fi

# Phosh drop-in: fix touchpanel ABS limits, connect PulseAudio, allow seat fallback, higher priority, Cairo GSK
mkdir -p /sysroot/etc/systemd/system/phosh.service.d
cat > /sysroot/etc/systemd/system/phosh.service.d/99-oppo-a31.conf <<'PHOSHCONF'
[Service]
ExecStartPre=+/usr/bin/python3 /usr/local/sbin/oppo-fix-touch.py
Environment=LIBSEAT_BACKEND=noop
Environment=PULSE_SERVER=unix:/run/user/32011/pulse/native
Environment=GSK_RENDERER=cairo
Nice=-5
PHOSHCONF

# Camera config: blacklist auxiliary 2MP/broken IDs (1,2,3), keep front (0) and main rear (4)
mkdir -p /sysroot/etc
if [ ! -f /sysroot/etc/droidian-camera.conf ] || $BB grep -q 'blacklist=""' /sysroot/etc/droidian-camera.conf; then
    cat > /sysroot/etc/droidian-camera.conf <<'CAMCONF'
[General]
blacklist="1,2,3"
backend=aal
CAMCONF
fi
if [ -f /sysroot/usr/share/applications/droidian-camera.desktop ]; then
    $BB sed -i 's|^Exec=/usr/bin/droidian-camera$|Exec=env QSG_RENDER_LOOP=basic /usr/bin/droidian-camera|' /sysroot/usr/share/applications/droidian-camera.desktop
fi

# Switch GTK4 default renderer to Cairo (avoids PowerVR GE8320 1.10 GL stalls)
if [ -f /sysroot/etc/profile.d/zz-gnome-vars.sh ]; then
    $BB sed -i 's/^export GSK_RENDERER=gl$/export GSK_RENDERER=cairo/' /sysroot/etc/profile.d/zz-gnome-vars.sh
fi

# Disable heavy background autostarts (overlay only; base system partition untouched)
rm -f /sysroot/etc/xdg/autostart/gnome-initial-setup-copy-worker.desktop \
      /sysroot/etc/xdg/autostart/gnome-initial-setup-first-login.desktop \
      /sysroot/etc/xdg/autostart/org.gnome.Software.desktop \
      /sysroot/etc/xdg/autostart/org.gnome.Evolution-alarm-notify.desktop 2>/dev/null || true

# Keep GPU at 680 MHz (OPP 0), raise MTK displowpower idletime 50ms->2000ms, silence IMGSRV spam, disable animations
mkdir -p /sysroot/etc/systemd/system/multi-user.target.wants
cat > /sysroot/etc/systemd/system/oppo-gpu-perf.service <<'GPUUNIT'
[Unit]
Description=Set PowerVR GE8320 to 680 MHz, raise display idletime, silence IMGSRV spam
After=lxc@android.service

[Service]
Type=oneshot
ExecStart=/bin/sh -c 'echo 680000 > /proc/gpufreq/gpufreq_opp_freq 2>/dev/null || true; echo 2000 > /sys/kernel/debug/displowpower/idletime 2>/dev/null || true; PID=$(pgrep -f "^/init$" | head -n 1); [ -n "$PID" ] && nsenter -t "$PID" -m -p -i -- /system/bin/setprop log.tag.IMGSRV S 2>/dev/null || true; HWC=$(pgrep -f "composer@2.1-service" | head -n 1); [ -n "$HWC" ] && renice -n -5 -p "$HWC" 2>/dev/null || true; for i in 1 2 3 4 5 6 7 8 9 10 11 12; do [ -S /run/user/32011/bus ] && break; sleep 2; done; [ -S /run/user/32011/bus ] && su -s /bin/sh droidian -c "DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/32011/bus gsettings set org.gnome.desktop.interface enable-animations false" 2>/dev/null || true; [ -S /run/user/32011/bus ] && su -s /bin/sh droidian -c "DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/32011/bus gsettings set org.gnome.settings-daemon.plugins.power power-button-action nothing" 2>/dev/null || true; [ -S /run/user/32011/bus ] && su -s /bin/sh droidian -c "DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/32011/bus gsettings set org.gnome.settings-daemon.plugins.power ambient-enabled false" 2>/dev/null || true'
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target
GPUUNIT
ln -sf /etc/systemd/system/oppo-gpu-perf.service /sysroot/etc/systemd/system/multi-user.target.wants/oppo-gpu-perf.service

# Single-slot (slot1 / /ril_0) oFono config for 4G LTE + D-Bus permission for droidian user (gnome-calls)
mkdir -p /sysroot/etc/ofono /sysroot/etc/dbus-1/system.d
cat > /sysroot/etc/ofono/binder.conf <<'OFONOCONF'
[Settings]
ExpectSlots = slot1

[slot1]
path = /ril_0
slot = 0
OFONOCONF
cat > /sysroot/etc/dbus-1/system.d/99-ofono-droidian.conf <<'DBUSCONF'
<!DOCTYPE busconfig PUBLIC "-//freedesktop//DTD D-BUS Bus Configuration 1.0//EN"
 "http://www.freedesktop.org/standards/dbus/1.0/busconfig.dtd">
<busconfig>
  <policy user="droidian">
    <allow send_destination="org.ofono"/>
    <allow send_interface="org.ofono.SimToolkitAgent"/>
    <allow send_interface="org.ofono.PushNotificationAgent"/>
    <allow send_interface="org.ofono.SmartMessagingAgent"/>
    <allow send_interface="org.ofono.PositioningRequestAgent"/>
    <allow send_interface="org.ofono.HandsfreeAudioAgent"/>
    <allow send_interface="org.ofono.VoiceCallAgent"/>
    <allow send_interface="org.ofono.NetworkMonitorAgent"/>
  </policy>
</busconfig>
DBUSCONF

# Power button: short press toggles backlight keeping audio playing, long press powers off
mkdir -p /sysroot/etc/systemd/logind.conf.d
cat > /sysroot/etc/systemd/logind.conf.d/99-oppo-powerkey.conf <<'PWRCONF'
[Login]
HandlePowerKey=ignore
HandlePowerKeyLongPress=poweroff
PWRCONF

cat > /sysroot/usr/local/sbin/oppo-powerkey.py <<'PWRPY'
#!/usr/bin/env python3
"""Rock-solid lcd-backlight + ScreenSaver toggle on short KEY_POWER press.

Fixes:
- Uses live hardware backlight brightness (cur > 0) instead of a stale boolean,
  so Phosh idle/wake never desyncs the toggle (no 2-press bugs).
- Absorbs electrical/driver bounce (<20ms) and panel-transition double-taps (<0.55s).
- Serializes org.gnome.ScreenSaver.SetActive calls so stale OFF never beats ON.
- Keeps short, generation-guarded off/on backlight assertions for lcm_suspend/resume.
- Preserves audio playback (never suspends CPU).
"""
import os
import struct
import subprocess
import threading
import time

EVENT_DEV = "/dev/input/event1"  # mtk-kpd
BL_PATH = "/sys/class/leds/lcd-backlight/brightness"
BUS_ADDR = "unix:path=/run/user/32011/bus"
UID_DROIDIAN = 32011
GID_DROIDIAN = 32011
EV_KEY = 1
KEY_POWER = 116
SHORT_PRESS_MIN = 0.02
SHORT_PRESS_MAX = 0.75
COOLDOWN_SEC = 0.55

state_lock = threading.Lock()
saved_bl = 512
last_toggle = 0.0
gen_id = 0
target_off = False

# Serialized D-Bus worker (always converges to latest target_off)
dbus_cond = threading.Condition()
dbus_pending = None
dbus_seq = 0


def read_bl() -> int:
    try:
        with open(BL_PATH, "r") as f:
            return int(f.read().strip())
    except Exception:
        return 0


def write_bl(val: int) -> None:
    try:
        with open(BL_PATH, "w") as f:
            f.write(f"{val}\n")
    except Exception:
        pass


def _drop_privs() -> None:
    os.setgid(GID_DROIDIAN)
    os.setuid(UID_DROIDIAN)


def dbus_worker() -> None:
    global dbus_pending
    env = os.environ.copy()
    env["DBUS_SESSION_BUS_ADDRESS"] = BUS_ADDR
    while True:
        with dbus_cond:
            while dbus_pending is None:
                dbus_cond.wait()
            active = dbus_pending
            dbus_pending = None
        arg = "boolean:true" if active else "boolean:false"
        try:
            subprocess.run(
                [
                    "dbus-send", "--session",
                    "--dest=org.gnome.ScreenSaver",
                    "/org/gnome/ScreenSaver",
                    "org.gnome.ScreenSaver.SetActive",
                    arg,
                ],
                env=env,
                preexec_fn=_drop_privs,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=3.0,
            )
        except Exception:
            pass


def queue_screensaver(active: bool) -> None:
    global dbus_pending, dbus_seq
    with dbus_cond:
        dbus_pending = active
        dbus_seq += 1
        dbus_cond.notify()


def guard_backlight(my_gen: int, want_off: bool, bl_val: int) -> None:
    """Short non-cumulative assertions to ride out lcm_suspend/lcm_resume races."""
    if want_off:
        delays = (0.15, 0.20, 0.30)  # t = 0.15, 0.35, 0.65s
    else:
        delays = (0.20, 0.30)        # t = 0.20, 0.50s
    for d in delays:
        time.sleep(d)
        with state_lock:
            if gen_id != my_gen or target_off != want_off:
                return
        cur = read_bl()
        if want_off and cur != 0:
            write_bl(0)
        elif not want_off and cur == 0:
            write_bl(bl_val)


def toggle_screen() -> None:
    global saved_bl, last_toggle, gen_id, target_off
    now = time.monotonic()
    with state_lock:
        if now - last_toggle < COOLDOWN_SEC:
            return
        last_toggle = now
        gen_id += 1
        my_gen = gen_id
        cur = read_bl()
        if cur > 0:
            if cur >= 64:
                saved_bl = cur
            target_off = True
            go_off = True
            bl_target = 0
            write_bl(0)
        else:
            target_off = False
            go_off = False
            bl_target = saved_bl if saved_bl >= 64 else 512
    # On wake: notify ScreenSaver first so lcm_resume starts cleanly, then set BL
    if go_off:
        queue_screensaver(True)
    else:
        queue_screensaver(False)
        write_bl(bl_target)
    threading.Thread(
        target=guard_backlight,
        args=(my_gen, go_off, bl_target),
        daemon=True,
    ).start()


def main() -> None:
    threading.Thread(target=dbus_worker, daemon=True).start()
    ev_fmt = "llHHi"
    ev_size = struct.calcsize(ev_fmt)
    while not os.path.exists(EVENT_DEV):
        time.sleep(1.0)
    fd = os.open(EVENT_DEV, os.O_RDONLY)
    t_down = None
    try:
        while True:
            raw = os.read(fd, ev_size)
            if not raw or len(raw) < ev_size:
                time.sleep(0.02)
                continue
            _, _, ev_type, code, value = struct.unpack(ev_fmt, raw)
            if ev_type != EV_KEY or code != KEY_POWER:
                continue
            if value == 1:
                t_down = time.monotonic()
            elif value == 0 and t_down is not None:
                held = time.monotonic() - t_down
                t_down = None
                if SHORT_PRESS_MIN <= held < SHORT_PRESS_MAX:
                    toggle_screen()
    finally:
        os.close(fd)


if __name__ == "__main__":
    main()
PWRPY
chmod 755 /sysroot/usr/local/sbin/oppo-powerkey.py

cat > /sysroot/etc/systemd/system/oppo-powerkey.service <<'PWRSVC'
[Unit]
Description=Oppo A31 short power-key screen-off toggle (keeps audio playing)
After=systemd-logind.service phosh.service

[Service]
Type=simple
ExecStart=/usr/bin/python3 /usr/local/sbin/oppo-powerkey.py
Restart=always
RestartSec=2

[Install]
WantedBy=multi-user.target
PWRSVC
ln -sf /etc/systemd/system/oppo-powerkey.service /sysroot/etc/systemd/system/multi-user.target.wants/oppo-powerkey.service

# Auto-configure slot1 (/ril_0) oFono defaults & Airtel 40494 APN for 4G LTE mobile data
cat > /sysroot/usr/local/sbin/oppo-data-init.sh <<'DATASH'
#!/bin/sh
set -u
export PATH=/sbin:/usr/sbin:/bin:/usr/bin

log() {
    echo "oppo-data: $*" > /dev/kmsg 2>/dev/null || true
    echo "oppo-data: $*" >> /run/oppo-data.log 2>/dev/null || true
}

# Wait up to 120s for /ril_0 SimManager Present=true
SIM_READY=0
for i in $(seq 1 60); do
    OUT="$(dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.SimManager.GetProperties 2>/dev/null || true)"
    if echo "$OUT" | grep -A1 '"Present"' | grep -q 'true'; then
        SIM_READY=1
        break
    fi
    sleep 2
done

if [ "$SIM_READY" -ne 1 ]; then
    log "no SIM present on /ril_0; skipping"
    exit 0
fi

# Ensure auto slot selection (never object path /ril_0)
dbus-send --system --print-reply --dest=org.ofono / org.nemomobile.ofono.ModemManager.SetDefaultDataSim string:auto >/dev/null 2>&1 || true
dbus-send --system --print-reply --dest=org.ofono / org.nemomobile.ofono.ModemManager.SetDefaultVoiceSim string:auto >/dev/null 2>&1 || true
log "SetDefaultDataSim=auto SetDefaultVoiceSim=auto"

SIM_PROPS="$(dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.SimManager.GetProperties 2>/dev/null || true)"
MCC="$(echo "$SIM_PROPS" | grep -A1 '"MobileCountryCode"' | sed -n 's/.*string "\([^"]*\)".*/\1/p' | head -n 1)"
MNC="$(echo "$SIM_PROPS" | grep -A1 '"MobileNetworkCode"' | sed -n 's/.*string "\([^"]*\)".*/\1/p' | head -n 1)"
log "SIM MCC=${MCC:-?} MNC=${MNC:-?}"

# Wait up to 30s for ConnectionManager /ril_0/context1
CTX_READY=0
for i in $(seq 1 15); do
    CTXS="$(dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.GetContexts 2>/dev/null || true)"
    if echo "$CTXS" | grep -q '"/ril_0/context1"'; then
        CTX_READY=1
        break
    fi
    sleep 2
done

if [ "$CTX_READY" -ne 1 ]; then
    log "/ril_0/context1 not ready; skipping"
    exit 0
fi

# Ensure ConnectionManager Powered=true and RoamingAllowed=true
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.SetProperty string:Powered variant:boolean:true >/dev/null 2>&1 || true
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.SetProperty string:RoamingAllowed variant:boolean:true >/dev/null 2>&1 || true

# Airtel India (404/94) requires airtelgprs.com (ip)
if [ "$MCC" = "404" ] && [ "$MNC" = "94" ]; then
    APN="$(dbus-send --system --print-reply --dest=org.ofono /ril_0/context1 org.ofono.ConnectionContext.GetProperties 2>/dev/null | grep -A1 '"AccessPointName"' | sed -n 's/.*string "\([^"]*\)".*/\1/p' | head -n 1)"
    if [ -z "$APN" ] || [ "$APN" = "internet" ]; then
        dbus-send --system --print-reply --dest=org.ofono /ril_0/context1 org.ofono.ConnectionContext.SetProperty string:AccessPointName variant:string:airtelgprs.com >/dev/null 2>&1 || true
        dbus-send --system --print-reply --dest=org.ofono /ril_0/context1 org.ofono.ConnectionContext.SetProperty string:Protocol variant:string:ip >/dev/null 2>&1 || true
        log "set Airtel APN airtelgprs.com (ip)"
    else
        log "existing APN=$APN"
    fi
fi

# Wait up to 30s for GPRS Attached=true, then activate context1 if inactive
ATTACHED=0
for i in $(seq 1 15); do
    CM_PROPS="$(dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.GetProperties 2>/dev/null || true)"
    if echo "$CM_PROPS" | grep -A1 '"Attached"' | grep -q 'true'; then
        ATTACHED=1
        break
    fi
    sleep 2
done

if [ "$ATTACHED" -eq 1 ]; then
    ACTIVE="$(dbus-send --system --print-reply --dest=org.ofono /ril_0/context1 org.ofono.ConnectionContext.GetProperties 2>/dev/null | grep -A1 '"Active"' | grep -q 'true' && echo yes || echo no)"
    if [ "$ACTIVE" = "no" ]; then
        dbus-send --system --print-reply --dest=org.ofono /ril_0/context1 org.ofono.ConnectionContext.SetProperty string:Active variant:boolean:true >/dev/null 2>&1 || true
        log "activated /ril_0/context1"
    else
        log "/ril_0/context1 already active"
    fi
else
    log "not attached yet (timeout)"
fi
log "done"
DATASH
chmod 755 /sysroot/usr/local/sbin/oppo-data-init.sh

cat > /sysroot/etc/systemd/system/oppo-data-init.service <<'DATAUNIT'
[Unit]
Description=Configure Oppo A31 slot1 oFono defaults and 4G LTE mobile data
After=lxc@android.service ofono.service NetworkManager.service
Wants=ofono.service

[Service]
Type=oneshot
ExecStart=/usr/local/sbin/oppo-data-init.sh
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target
DATAUNIT
ln -sf /etc/systemd/system/oppo-data-init.service /sysroot/etc/systemd/system/multi-user.target.wants/oppo-data-init.service

# Fix bashism in Droidian's bluebinder_post.sh (`==` -> `=` under /bin/sh)
if [ -f /sysroot/usr/bin/droid/bluebinder_post.sh ]; then
    $BB sed -i 's/ == / = /g' /sysroot/usr/bin/droid/bluebinder_post.sh
fi

# Mask droidian-boot-wlan.service so it does not write /dev/wmtWifi before wlan_drv_gen4m.ko loads
mkdir -p /sysroot/etc/systemd/system
ln -sf /dev/null /sysroot/etc/systemd/system/droidian-boot-wlan.service

# Connectivity init script: load wmt_drv, bt_drv, wmt_chrdev_wifi, fixed wlan_drv_gen4m, set BT MAC, enable Wi-Fi & BT
cat > /sysroot/usr/local/sbin/oppo-load-conn.sh <<'CONNSH'
#!/bin/sh
set -u
export PATH=/sbin:/usr/sbin:/bin:/usr/bin

log() {
    echo "oppo-conn: $*" > /dev/kmsg 2>/dev/null || true
    echo "oppo-conn: $*" >> /run/oppo-conn.log 2>/dev/null || true
}

# Stop bluebinder while initializing connsys so BT_open/BT_close cannot race Wi-Fi bring-up
systemctl stop bluebinder.service 2>/dev/null || true

load_ko() {
    ko="$1"
    mod="$2"
    if ! lsmod | grep -q "^${mod} "; then
        log "insmod $ko"
        insmod "/lib/modules/oppo/$ko" || {
            log "FAILED insmod $ko"
            return 1
        }
    fi
}

load_ko wmt_drv.ko wmt_drv || exit 1
sleep 2
load_ko bt_drv.ko bt_drv || exit 1
sleep 1
load_ko wmt_chrdev_wifi.ko wmt_chrdev_wifi || exit 1
sleep 1
chmod 666 /dev/wmtdetect /dev/stpwmt /dev/wmtWifi /dev/stpbt /dev/vhci 2>/dev/null || true

PID="$(pgrep -f '^/init$' | head -n 1)"
READY="no"
for i in $(seq 1 30); do
    if [ -n "$PID" ]; then
        READY="$(nsenter -t "$PID" -m -p -i -- /system/bin/getprop vendor.connsys.driver.ready 2>/dev/null || true)"
        [ "$READY" = "yes" ] && break
    fi
    sleep 1
done
log "connsys ready=$READY"
sleep 2

# Read factory BT MAC read-only from nvdata for bluebinder
mkdir -p /var/lib/bluetooth
if [ ! -s /var/lib/bluetooth/board-address ]; then
    BT_HEX=""
    if [ -r /mnt/vendor/nvdata/APCFG/APRDEB/BT_Addr ]; then
        BT_HEX="$(od -An -tx1 -N6 /mnt/vendor/nvdata/APCFG/APRDEB/BT_Addr 2>/dev/null | tr -s ' \n' ':' | sed 's/^://;s/:$//' | tr 'a-f' 'A-F')"
    fi
    if [ -z "$BT_HEX" ] && [ -n "$PID" ]; then
        BT_HEX="$(nsenter -t "$PID" -m -p -i -- /system/bin/sh -c 'od -An -tx1 -N6 /mnt/vendor/nvdata/APCFG/APRDEB/BT_Addr 2>/dev/null' 2>/dev/null | tr -s ' \n' ':' | sed 's/^://;s/:$//' | tr 'a-f' 'A-F')"
    fi
    if [ ${#BT_HEX} -eq 17 ]; then
        echo "$BT_HEX" > /var/lib/bluetooth/board-address
        log "BT MAC set $BT_HEX"
    else
        log "BT MAC not found (len=${#BT_HEX})"
    fi
fi

# Load fixed wlan_drv_gen4m.ko (built with -mstrict-align + memcpy_toio + glResetInit order)
load_ko wlan_drv_gen4m.ko wlan_6765_axi || true
sleep 2

# Only trigger /dev/wmtWifi if wlan0 was not already probed by wmt_wlan_reg
if [ ! -d /sys/class/net/wlan0 ] && [ -w /dev/wmtWifi ]; then
    log "enabling /dev/wmtWifi"
    echo 1 > /dev/wmtWifi 2>/dev/null || true
    sleep 3
fi
[ -d /sys/class/net/wlan0 ] && log "wlan0 present" || log "wlan0 missing"

# Start bluebinder now that /dev/stpbt, board-address, and wlan0 are settled
systemctl start --no-block bluebinder.service 2>/dev/null || true
log "done"
CONNSH
chmod 755 /sysroot/usr/local/sbin/oppo-load-conn.sh

cat > /sysroot/etc/systemd/system/oppo-conn-init.service <<'CONNUNIT'
[Unit]
Description=Load Oppo A31 MediaTek Wi-Fi and Bluetooth kernel modules
After=lxc@android.service NetworkManager.service
Before=bluebinder.service
Wants=lxc@android.service

[Service]
Type=oneshot
ExecStart=/usr/local/sbin/oppo-load-conn.sh
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target
CONNUNIT
ln -sf /etc/systemd/system/oppo-conn-init.service /sysroot/etc/systemd/system/multi-user.target.wants/oppo-conn-init.service

# Start USB RNDIS + DHCP before handing off to systemd (NO initrd telnetd so port 23 stays free)
setup_usb

# Ensure busybox and PID-1 pre-exec wrapper exist inside rootfs overlay
rm -f /sysroot/etc/systemd/system/sysinit.target.wants/oppo-a31-debug.service \
      /sysroot/etc/systemd/system/multi-user.target.wants/oppo-a31-debug.service \
      /sysroot/etc/systemd/system/oppo-a31-debug.service 2>/dev/null || true
if [ ! -s /sysroot/usr/local/sbin/busybox ]; then
    cp "$BB" /sysroot/usr/local/sbin/busybox 2>/dev/null || true
    chmod 755 /sysroot/usr/local/sbin/busybox 2>/dev/null || true
fi
rm -f /sysroot/usr/local/sbin/bb 2>/dev/null || true
cat > /sysroot/usr/local/sbin/oppo-entry.sh <<'ENTRY'
#!/bin/sh
echo 1500 > /sys/class/leds/lcd-backlight/brightness 2>/dev/null || true
chmod 666 /dev/binder /dev/hwbinder /dev/vndbinder /dev/anbox-binder /dev/anbox-hwbinder /dev/anbox-vndbinder /dev/ashmem /dev/ion /dev/pvr_sync /dev/dri/* /dev/fb0 /dev/mtk_* 2>/dev/null || true
echo "OPPO_A31_DEBIAN_ENTRY_OK" > /dev/kmsg 2>/dev/null || true
[ -e /dev/tty0 ] && echo "OPPO_A31_DEBIAN_ENTRY_OK" > /dev/tty0 2>/dev/null || true
for i in rndis0 usb0; do
    /usr/local/sbin/busybox ifconfig "$i" 192.168.2.15 netmask 255.255.255.0 up 2>/dev/null && break
done
/usr/local/sbin/busybox telnetd -p 23 -l /bin/bash 2>/dev/null &
exec /lib/systemd/systemd --log-target=kmsg
ENTRY
chmod 755 /sysroot/usr/local/sbin/oppo-entry.sh

# Move pseudo-filesystems into new root and switch_root to Debian via oppo-entry.sh
$BB mount --move /proc /sysroot/proc 2>/dev/null || true
$BB mount --move /sys /sysroot/sys 2>/dev/null || true
$BB mount --move /dev /sysroot/dev 2>/dev/null || true

if [ -x /sysroot/usr/local/sbin/oppo-entry.sh ]; then
    echo "DROIDIAN_SWITCH_ROOT: $SYSPART (ro+overlay) -> /usr/local/sbin/oppo-entry.sh" > /sysroot/dev/kmsg 2>/dev/null || true
    exec $BB switch_root /sysroot /usr/local/sbin/oppo-entry.sh
else
    echo "DROIDIAN_SWITCH_ROOT: $SYSPART -> /sbin/init (no wrapper)" > /sysroot/dev/kmsg 2>/dev/null || true
    exec $BB switch_root /sysroot /sbin/init
fi
rescue "switch_root failed"
EOF
chmod +x "$STAGE_DIR/init"

find . | cpio -H newc -o --quiet | gzip -9 > "$OUT_INITRD"
echo "Built $OUT_INITRD ($(stat -c%s "$OUT_INITRD") bytes)"

python3 "$SCRIPT_DIR/pack_bootimg.py" \
    --deviceinfo "$REPO_DIR/deviceinfo" \
    --kernel "$KERNEL_IMG" \
    --ramdisk "$OUT_INITRD" \
    --cmdline "bootopt=64S3,32N2,64N2 console=tty0 androidboot.hardware=mt6765 androidboot.selinux=permissive apparmor=1 security=apparmor systemd.unified_cgroup_hierarchy=0" \
    -o "$OUT_BOOT"
ls -lh "$OUT_BOOT"
