#!/bin/sh
# Configure Waydroid (HALIUM_9 + PowerVR Rogue GE8320 + optional GAPPS + Phosh shortcut)
# on Oppo A31 (CPH2015 / MT6765) running Droidian 101 with halium-boot-droidian-btwifi-v7.img.
#
# Run as root on the phone AFTER installing:
#   apt install waydroid waydroid-system waydroid-vendor-28 waydroid-sensors python3-gbinder
#   waydroid init -f  (or ensure /var/lib/waydroid/waydroid.cfg uses HALIUM_9 + anbox-* binders)
#
# Safe & idempotent: keeps .orig backups and leaves host /vendor untouched.
set -eu

if [ "$(id -u)" -ne 0 ]; then
    echo "Run as root." >&2
    exit 1
fi

for node in /dev/anbox-binder /dev/anbox-hwbinder /dev/anbox-vndbinder; do
    if [ ! -e "$node" ]; then
        echo "Missing $node — boot halium-boot-droidian-btwifi-v7.img first." >&2
        exit 1
    fi
done

echo "[1/7] Patching waydroid-net.sh (kernel 4.9 lacks XT_TARGET_CHECKSUM)..."
NET_SH=/usr/lib/waydroid/data/scripts/waydroid-net.sh
if [ -f "$NET_SH" ]; then
    cp -n "$NET_SH" "$NET_SH.orig"
    sed -i 's/\(-j CHECKSUM --checksum-fill\)$/\1 || true/' "$NET_SH"
fi

echo "[2/7] Preparing clean EGL dirs without host libEGL/libGLES symlinks..."
mkdir -p /var/lib/waydroid/egl32 /var/lib/waydroid/egl64
rm -f /var/lib/waydroid/egl32/* /var/lib/waydroid/egl64/*
for f in /vendor/lib/egl/*.so; do
    [ -L "$f" ] && continue
    [ -f "$f" ] && cp -a "$f" /var/lib/waydroid/egl32/
done
for f in /vendor/lib64/egl/*.so; do
    [ -L "$f" ] && continue
    [ -f "$f" ] && cp -a "$f" /var/lib/waydroid/egl64/
done

echo "[3/7] Preparing hw{32,64} dirs with vendor.img hw/ + host gralloc.mt6765.so..."
VENDOR_IMG=/usr/share/waydroid-extra/images/vendor.img
mkdir -p /var/lib/waydroid/hw32 /var/lib/waydroid/hw64 /tmp/wd_vendor_mnt
umount /tmp/wd_vendor_mnt 2>/dev/null || true
mount -o ro,loop "$VENDOR_IMG" /tmp/wd_vendor_mnt
rm -rf /var/lib/waydroid/hw32/* /var/lib/waydroid/hw64/*
cp -a /tmp/wd_vendor_mnt/lib/hw/. /var/lib/waydroid/hw32/
cp -a /tmp/wd_vendor_mnt/lib64/hw/. /var/lib/waydroid/hw64/
cp -a /vendor/lib/hw/gralloc.mt6765.so /var/lib/waydroid/hw32/
cp -a /vendor/lib64/hw/gralloc.mt6765.so /var/lib/waydroid/hw64/
umount /tmp/wd_vendor_mnt
rmdir /tmp/wd_vendor_mnt

echo "[4/7] Patching Waydroid images.py and lxc.py..."
IMAGES_PY=/usr/lib/waydroid/tools/helpers/images.py
LXC_PY=/usr/lib/waydroid/tools/helpers/lxc.py
CONFIG_NODES=/var/lib/waydroid/lxc/waydroid/config_nodes

cp -n "$IMAGES_PY" "$IMAGES_PY.orig"
python3 - <<'PY'
import pathlib

p = pathlib.Path("/usr/lib/waydroid/tools/helpers/images.py")
t = p.read_text()
old = """    for egl_path in ["/vendor/lib/egl", "/vendor/lib64/egl"]:
        if os.path.isdir(egl_path):
            helpers.mount.bind(
                args, egl_path, tools.config.defaults["rootfs"] + egl_path)"""
new = """    for egl_path in ["/vendor/lib/egl", "/vendor/lib64/egl"]:
        if os.path.isdir(egl_path):
            src_egl = "/var/lib/waydroid/egl64" if ("lib64" in egl_path and os.path.isdir("/var/lib/waydroid/egl64")) else ("/var/lib/waydroid/egl32" if ("lib/egl" in egl_path and os.path.isdir("/var/lib/waydroid/egl32")) else egl_path)
            helpers.mount.bind(
                args, src_egl, tools.config.defaults["rootfs"] + egl_path)
    for src_hw, dst_hw in [("/var/lib/waydroid/hw32", "/vendor/lib/hw"), ("/var/lib/waydroid/hw64", "/vendor/lib64/hw")]:
        if os.path.isdir(src_hw):
            helpers.mount.bind(
                args, src_hw, tools.config.defaults["rootfs"] + dst_hw)"""
if "/var/lib/waydroid/hw64" not in t:
    assert old in t, "images.py pattern not found"
    p.write_text(t.replace(old, new, 1))
PY

cp -n "$LXC_PY" "$LXC_PY.orig"
python3 - <<'PY'
import pathlib

p = pathlib.Path("/usr/lib/waydroid/tools/helpers/lxc.py")
t = p.read_text()
old = '        make_entry("/vendor", "vendor_extra", options="rbind,optional 0 0")'
new = (
    old
    + '\n        make_entry("/var/lib/waydroid/egl32", "vendor_extra/lib/egl", options="bind,optional 0 0")'
    + '\n        make_entry("/var/lib/waydroid/egl64", "vendor_extra/lib64/egl", options="bind,optional 0 0")'
)
if "/var/lib/waydroid/egl64" not in t:
    assert old in t, "lxc.py pattern not found"
    p.write_text(t.replace(old, new, 1))
PY

if [ -f "$CONFIG_NODES" ]; then
    cp -n "$CONFIG_NODES" "$CONFIG_NODES.orig"
    python3 - <<'PY'
import pathlib

p = pathlib.Path("/var/lib/waydroid/lxc/waydroid/config_nodes")
t = p.read_text()
old = "lxc.mount.entry = /vendor vendor_extra none rbind,optional 0 0"
new = (
    old
    + "\nlxc.mount.entry = /var/lib/waydroid/egl32 vendor_extra/lib/egl none bind,optional 0 0"
    + "\nlxc.mount.entry = /var/lib/waydroid/egl64 vendor_extra/lib64/egl none bind,optional 0 0"
)
if "/var/lib/waydroid/egl64 vendor_extra" not in t:
    assert old in t, "config_nodes pattern not found"
    p.write_text(t.replace(old, new, 1))
PY
fi

echo "[5/7] Setting PowerVR/MTK & Codec2 props in waydroid_base.prop..."
BASE_PROP=/var/lib/waydroid/waydroid_base.prop
touch "$BASE_PROP"
cp -n "$BASE_PROP" "$BASE_PROP.orig"
set_prop() {
    key="$1"
    val="$2"
    if grep -q "^${key}=" "$BASE_PROP"; then
        sed -i "s|^${key}=.*|${key}=${val}|" "$BASE_PROP"
    else
        echo "${key}=${val}" >> "$BASE_PROP"
    fi
}
set_prop ro.hardware.gralloc mt6765
set_prop ro.hardware.egl mtk
set_prop debug.stagefright.ccodec 0

echo "[6/8] Installing Play Store WebView camera crash guard..."
cat <<'SH' > /usr/local/sbin/oppo-waydroid-playstore-fix.sh
#!/bin/sh
# Prevents WebViewGoogle 111 VideoCaptureFactory.getDeviceName() NullPointerException
# on Oppo A31 camera metadata (1 of 5 cameras lacks android.lens.facing) during
# Google Play Store Sign-In (MinuteMaidActivity).
while true; do
    WDPID="$(lxc-info -P /var/lib/waydroid/lxc -n waydroid -pH 2>/dev/null || true)"
    if [ -n "$WDPID" ]; then
        CS="$(nsenter -t "$WDPID" -m -p -i -u -n -- /system/bin/getprop init.svc.cameraserver 2>/dev/null || true)"
        if [ "$CS" = "running" ]; then
            nsenter -t "$WDPID" -m -p -i -u -n -- /system/bin/setprop ctl.stop cameraserver 2>/dev/null || true
            nsenter -t "$WDPID" -m -p -i -u -n -- /system/bin/pm revoke com.google.android.gms android.permission.CAMERA 2>/dev/null || true
            nsenter -t "$WDPID" -m -p -i -u -n -- /system/bin/cmd appops set com.google.android.gms CAMERA ignore 2>/dev/null || true
            nsenter -t "$WDPID" -m -p -i -u -n -- /system/bin/cmd appops set com.android.vending CAMERA ignore 2>/dev/null || true
        fi
    fi
    sleep 5
done
SH
chmod 755 /usr/local/sbin/oppo-waydroid-playstore-fix.sh

cat <<'SVC' > /etc/systemd/system/oppo-waydroid-playstore-fix.service
[Unit]
Description=Keep Waydroid cameraserver stopped for WebView 111 Play Store Sign-In
After=waydroid-container.service

[Service]
Type=simple
ExecStart=/usr/local/sbin/oppo-waydroid-playstore-fix.sh
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
SVC
systemctl daemon-reload
systemctl enable oppo-waydroid-playstore-fix.service
systemctl restart oppo-waydroid-playstore-fix.service || true

echo "[7/8] Installing /usr/local/bin/waydroid-ui and Phosh desktop shortcut..."
cat <<'SH' > /usr/local/bin/waydroid-ui
#!/bin/sh
export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"
export WAYLAND_DISPLAY="${WAYLAND_DISPLAY:-wayland-0}"
export DBUS_SESSION_BUS_ADDRESS="${DBUS_SESSION_BUS_ADDRESS:-unix:path=$XDG_RUNTIME_DIR/bus}"
if ! waydroid status 2>/dev/null | grep -q "Session:.*RUNNING"; then
    nohup waydroid session start >/tmp/waydroid-session.log 2>&1 &
    for i in $(seq 1 20); do
        waydroid status 2>/dev/null | grep -q "Session:.*RUNNING" && break
        sleep 1
    done
fi
exec waydroid show-full-ui
SH
chmod 755 /usr/local/bin/waydroid-ui

mkdir -p /home/droidian/.local/share/applications
cat <<'DESK' > /home/droidian/.local/share/applications/Waydroid.desktop
[Desktop Entry]
Type=Application
Name=Waydroid
Comment=Launch Android 13 (Waydroid) full UI
Exec=/usr/local/bin/waydroid-ui
Icon=/usr/share/icons/hicolor/512x512/apps/waydroid.png
Terminal=false
NoDisplay=false
Categories=Utility;System;
X-Purism-FormFactor=Workstation;Mobile;
DESK
chown droidian:droidian /home/droidian/.local/share/applications/Waydroid.desktop
chmod 644 /home/droidian/.local/share/applications/Waydroid.desktop
su -s /bin/sh droidian -c "update-desktop-database /home/droidian/.local/share/applications" 2>/dev/null || true
gtk-update-icon-cache -f -t /usr/share/icons/hicolor 2>/dev/null || true

echo "[8/8] Done."
echo "Next steps:"
echo "  - Restart waydroid-container.service (and phosh.service if Waydroid was just installed)."
echo "  - For Google Play Store (GAPPS), place system.img at /var/lib/waydroid/images/system.img,"
echo "    symlink vendor.img -> /usr/share/waydroid-extra/images/vendor.img,"
echo "    set images_path = /var/lib/waydroid/images in /var/lib/waydroid/waydroid.cfg,"
echo "    wipe /home/droidian/.local/share/waydroid/data/*, and register your GSF ID at"
echo "    https://www.google.com/android/uncertified/"
