import phone_cmd

script = r'''
echo "=== 1. STOP LOOP ==="
systemctl stop phosh.service android-service@hwcomposer.service lxc@android.service 2>/dev/null || true
pkill -9 -f 'lxc-start -d -n android' 2>/dev/null || true
pkill -9 -f 'mount-android' 2>/dev/null || true
lxc-stop -k -n android 2>/dev/null || true
sleep 1

echo "=== 2. APPLY ALL FIXES IN RAM (NOTE: p37 is eMMC WP!) ==="
cat > /usr/lib/lxc-android/mount-android <<'EOF'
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
mkdir -p /lib/firmware
ln -sf /android/vendor/firmware/* /lib/firmware/ 2>/dev/null || true
chmod 666 /dev/binder /dev/hwbinder /dev/vndbinder /dev/ashmem /dev/ion /dev/pvr_sync /dev/dri/* /dev/fb0 /dev/mtk_* 2>/dev/null || true
EOF
chmod 755 /usr/lib/lxc-android/mount-android

sed -i '/binderfs/d' /var/lib/lxc/android/config
if ! grep -q "rm -rf /dev/__properties__" /var/lib/lxc/android/pre-start.sh; then
    sed -i '/# Halium 9/a \    rm -rf /dev/__properties__/* /dev/socket/* 2>/dev/null || true' /var/lib/lxc/android/pre-start.sh
fi

echo "=== 3. FIX /android/system + FIRMWARE + PERMS ==="
mkdir -p /android/system /lib/firmware /dev/__properties__ /dev/socket
mount --make-rprivate /android 2>/dev/null || true
mountpoint -q /android/system || mount --bind /var/lib/lxc/android/rootfs/system /android/system
ln -sf /android/vendor/firmware/* /lib/firmware/ 2>/dev/null || true
rm -rf /dev/__properties__/* /dev/socket/* 2>/dev/null || true
chmod 755 /dev/__properties__
chmod 777 /dev/socket
chmod 666 /dev/binder /dev/hwbinder /dev/vndbinder /dev/ashmem /dev/ion /dev/pvr_sync /dev/dri/* /dev/fb0 /dev/mtk_* 2>/dev/null || true

echo "=== 4. CHECK p40 / p39 TYPE (read-only) ==="
blkid /dev/mmcblk0p39 /dev/mmcblk0p40 2>&1
ls -la /dev/hwbinder /dev/vndbinder /dev/binder /lib/firmware/rgx.fw
wc -l /proc/self/mountinfo
'''

print(phone_cmd.run(script, timeout=18.0))
