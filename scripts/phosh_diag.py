#!/usr/bin/env python3
import phone_cmd

cmd = r"""
PID=$(lxc-info -n android -pH)
echo "=== LXC PID=$PID ==="
echo "=== HWSM / VINTF / GRALLOC / IALLOCATOR ==="
timeout 2 nsenter -t $PID -m -p -i -- /system/bin/logcat -d 2>&1 | grep -iE 'hwservicemanager|vintf|manifest|IAllocator|IComposer|gralloc|pvrsrv' | tail -n 30
echo "=== RUN PHOC DIRECT (as root, 3s) ==="
XDG_RUNTIME_DIR=/tmp/phoc-rt WLR_BACKENDS=hwcomposer,libinput EGL_PLATFORM=hwcomposer WLR_HWC_SKIP_VERSION_CHECK=1 timeout 3 /usr/bin/phoc -v -C /usr/share/phosh/phoc.ini 2>&1 | tail -n 30
echo "=== CHECK /vendor/etc/vintf/manifest.xml ==="
grep -n -C 2 -iE 'graphics|allocator|composer' /android/vendor/etc/vintf/manifest.xml /android/vendor/manifest.xml 2>&1 | head -n 30
echo "=== CHECK GRALLOC LIBS ==="
ls -la /android/vendor/lib64/hw/*gralloc* /android/vendor/lib64/hw/*graphics* /android/vendor/lib/hw/*gralloc* 2>&1
"""
print(phone_cmd.run(cmd, timeout=20.0))
