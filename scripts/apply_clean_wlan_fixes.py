#!/usr/bin/env python3
"""Apply only the clean real fixes to gen4m after git checkout."""
from pathlib import Path

base = Path.home() / "cph2015-build/oppo-a31/vendor/mediatek/kernel_modules/connectivity/wlan/core/gen4m"

# 1. fw_dl.c: use memcpy_toio on ioremap_nocache EMI memory
p = base / "chips/common/fw_dl.c"
s = p.read_text()
old = "\tkalMemCopy((pucEmiBaseAddr + u4Offset), pucStartPtr, u4Len);"
new = "\tmemcpy_toio((pucEmiBaseAddr + u4Offset), pucStartPtr, u4Len);"
assert old in s, "fw_dl kalMemCopy not found"
s = s.replace(old, new, 1)
p.write_text(s)

# 2. gl_init.c: initialize reset workqueue before glRegisterBus
p = base / "os/linux/gl_init.c"
s = p.read_text()
old = (
    "\tret = ((glRegisterBus(wlanProbe,\n"
    "\t\t\t      wlanRemove) == WLAN_STATUS_SUCCESS) ? 0 : -EIO);\n\n"
    "\tif (ret == -EIO) {\n"
    "\t\tkalUninitIOBuffer();\n"
    "\t\treturn ret;\n"
    "\t}\n"
    "#if (CFG_CHIP_RESET_SUPPORT)\n"
    "\tglResetInit();\n"
    "#endif"
)
new = (
    "#if (CFG_CHIP_RESET_SUPPORT)\n"
    "\tglResetInit();\n"
    "#endif\n"
    "\tret = ((glRegisterBus(wlanProbe,\n"
    "\t\t\t      wlanRemove) == WLAN_STATUS_SUCCESS) ? 0 : -EIO);\n\n"
    "\tif (ret == -EIO) {\n"
    "#if (CFG_CHIP_RESET_SUPPORT)\n"
    "\t\tglResetUninit();\n"
    "#endif\n"
    "\t\tkalUninitIOBuffer();\n"
    "\t\treturn ret;\n"
    "\t}"
)
assert old in s, "gl_init glRegisterBus block not found"
s = s.replace(old, new, 1)
p.write_text(s)

print("CLEAN FIXES APPLIED")
