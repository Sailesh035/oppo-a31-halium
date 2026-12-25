#!/usr/bin/env python3
import phone_cmd

cmd = r"""
PID=$(lxc-info -n android -pH)
echo "=== LXC PID=$PID ==="
getprop init.svc.vendor.gralloc-2-0
getprop init.svc.vendor.hwcomposer-2-1
echo "=== CHECK LOGCAT FOR HWC/GRALLOC ==="
timeout 2 nsenter -t $PID -m -p -i -- /system/bin/logcat -d 2>&1 | grep -iE 'hwcomposer|gralloc|pvrsrv|pvr|allocator|surfaceflinger|disp' | tail -n 30
echo "=== SETPROP START ==="
setprop ctl.start vendor.gralloc-2-0
setprop ctl.start vendor.hwcomposer-2-1
sleep 2
echo "gralloc=$(getprop init.svc.vendor.gralloc-2-0) hwc=$(getprop init.svc.vendor.hwcomposer-2-1)"
ps -ef | grep -E 'composer|allocator|gralloc|phosh|phoc' | head -n 15
echo "=== START PHOSH ==="
systemctl start android-service@hwcomposer.service 2>&1
sleep 2
systemctl start phosh.service 2>&1
sleep 4
systemctl status android-service@hwcomposer.service phosh.service --no-pager 2>&1 | head -n 40
"""
print(phone_cmd.run(cmd, timeout=20.0))
