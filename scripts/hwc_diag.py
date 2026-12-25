#!/usr/bin/env python3
import phone_cmd

cmd = r"""
PID=$(lxc-info -n android -pH)
echo "PID=$PID"
ls -la /proc/$PID/root/dev/null /proc/$PID/root/dev/pvr* /proc/$PID/root/dev/dri/* /proc/$PID/root/dev/mtk_disp_mgr 2>&1
echo ---ALLOC---
timeout 2 nsenter -t $PID -m -p -i -- /vendor/bin/hw/android.hardware.graphics.allocator@2.0-service 2>&1
echo ---HWC---
timeout 2 nsenter -t $PID -m -p -i -- /vendor/bin/hw/android.hardware.graphics.composer@2.1-service 2>&1
echo ---LOGCAT---
timeout 2 nsenter -t $PID -m -p -i -- /system/bin/logcat -d -t 50 2>&1 | tail -n 30
echo ---PROPS---
getprop init.svc.vendor.hwcomposer-2-1
getprop init.svc.vendor.gralloc-2-0
"""
print(phone_cmd.run(cmd, timeout=10.0))
