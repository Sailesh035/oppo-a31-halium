#!/usr/bin/env python3
import phone_cmd

cmd = r"""
echo ---OS---
chroot /sysroot cat /etc/os-release 2>&1
echo ---LXC_CHECK---
chroot /sysroot lxc-checkconfig 2>&1
echo ---BINDER---
ls -la /dev/*binder* /dev/ashmem 2>&1
echo ---FB_PARAMS---
cat /sys/class/graphics/fb0/modes /sys/class/graphics/fb0/stride /sys/class/graphics/fb0/virtual_size /sys/class/graphics/fb0/bits_per_pixel /sys/class/leds/lcd-backlight/brightness 2>&1
echo 1800 > /sys/class/leds/lcd-backlight/brightness
echo ---FB_PAINT---
chroot /sysroot python3 -c "f=open('/dev/fb0','r+b',buffering=0); f.write(b'\x00\x99\xff\xff'*(736*1600)); f.close(); print('PAINTED_OK')" 2>&1
echo ---ANDROID_MOUNTS---
ls /sysroot/android/vendor /sysroot/android/odm /sysroot/android/persist 2>&1
"""
print(phone_cmd.run(cmd, timeout=8.0))
