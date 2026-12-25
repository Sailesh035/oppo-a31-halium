#!/usr/bin/env python3
import phone_cmd

cmd = r"""
echo ---FB_PAN---
chroot /sysroot python3 -c "
import fcntl, struct, os
fd = os.open('/dev/fb0', os.O_RDWR)
vinfo = bytearray(160)
fcntl.ioctl(fd, 0x4600, vinfo)  # FBIOGET_VSCREENINFO
xres, yres, xres_v, yres_v = struct.unpack_from('<4I', vinfo, 0)
print('vinfo:', xres, yres, xres_v, yres_v, 'bpp:', struct.unpack_from('<I', vinfo, 24)[0])
# Trigger FBIOPAN_DISPLAY (0x4606) with yoffset=0 to flush mtkfb
struct.pack_into('<2I', vinfo, 16, 0, 0)
try:
    fcntl.ioctl(fd, 0x4606, vinfo)
    print('FBIOPAN_DISPLAY OK')
except Exception as e:
    print('FBIOPAN_DISPLAY ERR:', e)
os.close(fd)
" 2>&1
echo ---FB_BL_BLANK---
cat /sys/class/graphics/fb0/blank 2>&1
echo 0 > /sys/class/graphics/fb0/blank 2>&1 || true
echo ---DMESG_FB---
dmesg | grep -iE 'mtkfb|disp|fb0|lcm|primary_display' | tail -n 20
echo ---CHECK_CGROUP_V1_V2---
ls -la /sys/fs/cgroup/ 2>&1
cat /proc/cgroups 2>&1
echo ---CHECK_UNIT_SYNTAX---
chroot /sysroot cat /usr/local/sbin/oppo-entry.sh 2>&1
echo ---TEST_MOUNT_CGROUP_AND_SD---
ls -la /sysroot/sbin/init /sysroot/lib/systemd/systemd 2>&1
echo ---CHECK_WMT---
ls -la /sysroot/android/vendor/bin/ | grep -iE 'wmt|wlan|hwcomposer|surface|gralloc|mtk' | head -n 20
"""
print(phone_cmd.run(cmd, timeout=8.0))
