import phone_cmd

script = r'''
echo "=== SYSTEMD LXC + HWCOMPOSER + PHOSH ==="
systemctl --no-pager status lxc@android.service android-service@hwcomposer.service phosh.service 2>&1 | head -n 60
echo "=== PS LXC ==="
ps -ef | grep -E "lxc|init|servicemanager|hwservicemanager|gralloc|composer|phoc|phosh" | grep -v grep | head -n 30
echo "=== UEVENTD / HWBINDER ==="
grep -rn "hwbinder" /var/lib/lxc/android/rootfs/ueventd* /android/vendor/ueventd* /android/vendor/etc/ueventd* /etc/udev/ /lib/udev/ 2>&1 | head -n 20
echo "=== CHECK /etc/udev/rules.d ==="
ls -la /etc/udev/rules.d/ /lib/udev/rules.d/*halium* /lib/udev/rules.d/*android* /lib/udev/rules.d/*binder* 2>&1
echo "=== CHECK /var/lib/lxc/android/rootfs/init*.rc hwbinder ==="
grep -rn "chmod.*hwbinder\|chown.*hwbinder" /var/lib/lxc/android/rootfs/init*.rc /android/vendor/etc/init/ 2>&1 | head -n 20
echo "=== JOURNALCTL lxc@android ==="
journalctl --no-pager -u lxc@android.service -n 30 2>&1
'''

print(phone_cmd.run(script, timeout=18.0))
