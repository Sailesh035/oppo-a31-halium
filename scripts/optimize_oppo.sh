#!/bin/sh
# Persistent performance & storage optimizations for Oppo A31 (CPH2015 / MT6765, Droidian 101 v7).
# Safe & idempotent: run as root on the phone.
set -eu

if [ "$(id -u)" -ne 0 ]; then
    echo "Run as root." >&2
    exit 1
fi

echo "[1/6] Configuring 2 GiB LZ4 zram swap..."
cat <<'SVC' > /etc/systemd/system/oppo-zram.service
[Unit]
Description=Configure 2 GiB LZ4 zram swap for Oppo A31
DefaultDependencies=no
After=local-fs.target
Before=swap.target

[Service]
Type=oneshot
RemainAfterExit=yes
ExecStart=/bin/sh -c 'if ! grep -q /dev/zram0 /proc/swaps; then swapoff /dev/zram0 2>/dev/null || true; echo 1 > /sys/block/zram0/reset 2>/dev/null || true; echo lz4 > /sys/block/zram0/comp_algorithm 2>/dev/null || true; echo 2147483648 > /sys/block/zram0/disksize; mkswap -L zram0 /dev/zram0; swapon -p 100 /dev/zram0; fi'
ExecStop=/bin/sh -c 'swapoff /dev/zram0 2>/dev/null || true'

[Install]
WantedBy=multi-user.target
SVC
systemctl daemon-reload
systemctl enable oppo-zram.service
systemctl start oppo-zram.service || true

echo "[2/6] Applying VM & TCP sysctls..."
cat <<'SYS' > /etc/sysctl.d/99-oppo-perf.conf
# Oppo A31 (MT6765, eMMC, 2GB lz4 zram) tuning
vm.swappiness = 60
vm.vfs_cache_pressure = 80
vm.dirty_background_ratio = 5
vm.dirty_ratio = 15
vm.page-cluster = 0
net.ipv4.tcp_congestion_control = cubic
net.core.rmem_max = 4194304
net.core.wmem_max = 4194304
SYS
sysctl -p /etc/sysctl.d/99-oppo-perf.conf || true

echo "[3/6] Setting eMMC I/O scheduler to deadline + read_ahead_kb=256..."
cat <<'UDEV' > /etc/udev/rules.d/60-oppo-io.rules
ACTION=="add|change", KERNEL=="mmcblk[0-9]", ATTR{queue/rotational}=="0", ATTR{queue/scheduler}="deadline", ATTR{queue/read_ahead_kb}="256"
UDEV
[ -w /sys/block/mmcblk0/queue/scheduler ] && echo deadline > /sys/block/mmcblk0/queue/scheduler || true
[ -w /sys/block/mmcblk0/queue/read_ahead_kb ] && echo 256 > /sys/block/mmcblk0/queue/read_ahead_kb || true

echo "[4/6] Capping journald & cleaning caches..."
mkdir -p /etc/systemd/journald.conf.d
cat <<'JRN' > /etc/systemd/journald.conf.d/99-oppo-opt.conf
[Journal]
SystemMaxUse=32M
RuntimeMaxUse=16M
MaxRetentionSec=3day
JRN
systemctl restart systemd-journald || true
journalctl --vacuum-size=32M >/dev/null 2>&1 || true
apt-get clean || true

echo "[5/6] Disabling dead/redundant services (keeping ofono & NetworkManager)..."
for svc in droidian-fpd.service nfcd.service lxc-net.service ModemManager.service; do
    systemctl stop "$svc" 2>/dev/null || true
    systemctl disable "$svc" 2>/dev/null || true
    systemctl reset-failed "$svc" 2>/dev/null || true
done

echo "[6/6] Tuning Waydroid animation scales to 0.5x (if running)..."
WDPID="$(lxc-info -P /var/lib/waydroid/lxc -n waydroid -pH 2>/dev/null || true)"
if [ -n "$WDPID" ]; then
    nsenter -t "$WDPID" -m -p -i -u -n -- /system/bin/settings put global window_animation_scale 0.5 2>/dev/null || true
    nsenter -t "$WDPID" -m -p -i -u -n -- /system/bin/settings put global transition_animation_scale 0.5 2>/dev/null || true
    nsenter -t "$WDPID" -m -p -i -u -n -- /system/bin/settings put global animator_duration_scale 0.5 2>/dev/null || true
fi

echo "Optimization complete."
