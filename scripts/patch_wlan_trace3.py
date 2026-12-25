#!/usr/bin/env python3
from pathlib import Path

base = Path.home() / "cph2015-build/oppo-a31/vendor/mediatek/kernel_modules/connectivity/wlan/core/gen4m"
p = base / "common/wlan_lib.c"
s = p.read_text()

# Add msleep(50) after each step trace right after wlanCheckWifiFunc so TCP kmsg flushes completely!
for tag in [
    "after wlanCheckWifiFunc status=0x%x\\n\", u4Status);",
    "step 2 QueryNicRes\\n\");",
    "step 2.9 DummyCmd\\n\");",
    "step 3 NicCapV1=%d\\n\", prAdapter->chip_info->isNicCapV1);",
    "step 4 NicCapV2\\n\");",
    "step 5 UpdateNicRes\\n\");",
    "step 5b PrintVer\\n\");",
    "step 6 BasicCfg\\n\");",
    "step 7 NetAddr\\n\");",
    "step 8 ApplyNetAddr\\n\");",
    "step 9 Indicate\\n\");",
    "step 10 Domain\\n\");",
    "step 11 ReclaimPM\\n\");",
    "step 12 AfterReclaimPM\\n\");",
]:
    target = f'pr_emerg("[WLAN-TRACE] {tag}'
    if target in s and (target + " msleep(50);") not in s:
        s = s.replace(target, target + " msleep(50);", 1)

# Also add traces inside wlanQueryNicCapabilityV2
old_v2 = "\t\twlanSendCommand(prAdapter, prCmdInfo);"
new_v2 = (
    '\t\tpr_emerg("[WLAN-TRACE] v2 before wlanSendCommand\\n"); msleep(50);\n'
    "\t\twlanSendCommand(prAdapter, prCmdInfo);\n"
    '\t\tpr_emerg("[WLAN-TRACE] v2 after wlanSendCommand\\n"); msleep(50);'
)
if "v2 before wlanSendCommand" not in s:
    assert old_v2 in s, "wlanSendCommand missing"
    s = s.replace(old_v2, new_v2, 1)

# Trace inside wlanDownloadFW exit and before step 2: print CSRBaseAddress & prGlueInfo
old_s2 = 'pr_emerg("[WLAN-TRACE] step 2 QueryNicRes\\n"); msleep(50);'
new_s2 = (
    'pr_emerg("[WLAN-TRACE] step 2 QueryNicRes CSR=%p prAdapter=%p\\n", '
    "prAdapter->prGlueInfo->rHifInfo.CSRBaseAddress, prAdapter); msleep(50);"
)
if "step 2 QueryNicRes CSR=" not in s:
    assert old_s2 in s
    s = s.replace(old_s2, new_s2, 1)

p.write_text(s)

# Also add 50ms sleep after after wlanDownloadFW and after emi dl
old_dl = 'pr_emerg("[WLAN-TRACE] after wlanDownloadFW status=0x%x\\n", u4Status);'
if old_dl in s and (old_dl + " msleep(50);") not in s:
    s = s.replace(old_dl, old_dl + " msleep(50);", 1)
    p.write_text(s)

# Wait: make sure linux/delay.h is included in wlan_lib.c
s = p.read_text()
if "linux/delay.h" not in s:
    s = s.replace('#include "precomp.h"', '#include "precomp.h"\n#include <linux/delay.h>', 1)
    p.write_text(s)

print("TRACE3 PATCHED")
