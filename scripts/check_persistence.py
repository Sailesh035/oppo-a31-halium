import phone_cmd

script = r'''
echo "=== STOP PHOSH/LXC LOOP ==="
systemctl stop phosh.service android-service@hwcomposer.service lxc@android.service 2>/dev/null || true
echo "=== CHECK / ROOT MOUNT + FW ==="
grep " / " /proc/self/mountinfo
ls -la /lib/firmware/rgx.fw 2>&1
ls -la /var/lib/lxc/android/pre-start.sh /var/lib/lxc/android/config 2>&1
echo "=== CHECK DMESG MMC/EXT4/MSDC ==="
dmesg | grep -iE "mmc|msdc|ext4|write.prot|remount|journal|corrupt" | head -n 40
'''

print(phone_cmd.run(script, timeout=15.0))
