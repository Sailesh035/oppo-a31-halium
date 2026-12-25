import phone_cmd

script = r'''
echo "=== CHECK android-mount.service ==="
cat /etc/systemd/system/android-mount.service 2>&1 || cat /lib/systemd/system/android-mount.service 2>&1
echo "=== WRITE FIXED /usr/lib/lxc-android/mount-android ==="
cat > /usr/lib/lxc-android/mount-android <<'EOF'
#!/bin/sh
mkdir -p /dev/cpuset
mountpoint -q /dev/cpuset || mount none /dev/cpuset -t cpuset -o nodev,noexec,nosuid

# Prevent mount propagation explosion when bind-mounting /vendor, /odm, /cache, /system
mount --make-rprivate /android 2>/dev/null || true

if ! mountpoint -q /var/lib/lxc/android/rootfs/vendor; then
    BIND_MOUNT_PATH="/var/lib/lxc/android/rootfs" /usr/sbin/mount-android.sh
fi

mkdir -p /android/system
if ! mountpoint -q /android/system; then
    mount --bind /var/lib/lxc/android/rootfs/system /android/system 2>/dev/null || true
    mount --make-private /android/system 2>/dev/null || true
fi

# Ensure vendor firmware symlinks and Halium/MTK device node permissions are ready
mkdir -p /lib/firmware
ln -sf /android/vendor/firmware/* /lib/firmware/ 2>/dev/null || true
chmod 666 /dev/binder /dev/hwbinder /dev/vndbinder /dev/ashmem /dev/ion /dev/pvr_sync /dev/dri/* /dev/fb0 /dev/mtk_* 2>/dev/null || true
EOF
chmod 755 /usr/lib/lxc-android/mount-android
sh -n /usr/lib/lxc-android/mount-android && echo "SYNTAX_OK"
rm -f /tmp/lxc_debug.log /tmp/lxc-android-debug.log
sync

echo "=== CHECK /usr/lib/lxc-android/mount-android ==="
cat /usr/lib/lxc-android/mount-android
echo "=== CHECK /var/lib/lxc/android/pre-start.sh ==="
head -n 55 /var/lib/lxc/android/pre-start.sh
echo "=== CHECK DF ==="
df -h / /tmp
'''

print(phone_cmd.run(script, timeout=15.0))
