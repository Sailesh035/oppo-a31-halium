#!/usr/bin/env python3
from pathlib import Path

base = Path.home() / "cph2015-build/oppo-a31/vendor/mediatek/kernel_modules/connectivity/wlan/core/gen4m"

# 1. fw_dl.c: memcpy_toio + trace
p = base / "chips/common/fw_dl.c"
s = p.read_text()
old = "\tkalMemCopy((pucEmiBaseAddr + u4Offset), pucStartPtr, u4Len);"
new = (
    '\tpr_emerg("[WLAN-TRACE] emi dl base=%pa size=%llx off=0x%x len=0x%x\\n", '
    "&gConEmiPhyBase, (unsigned long long)gConEmiSize, u4Offset, u4Len);\n"
    "\tmemcpy_toio((pucEmiBaseAddr + u4Offset), pucStartPtr, u4Len);\n"
    '\tpr_emerg("[WLAN-TRACE] emi dl memcpy_toio ok\\n");'
)
if "emi dl memcpy_toio ok" not in s:
    assert old in s, "fw_dl old missing"
    s = s.replace(old, new, 1)
    p.write_text(s)

# 2. gl_init.c: move glResetInit before glRegisterBus + trace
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
    '\tpr_emerg("[WLAN-TRACE] initWlan before glRegisterBus\\n");\n'
    "\tret = ((glRegisterBus(wlanProbe,\n"
    "\t\t\t      wlanRemove) == WLAN_STATUS_SUCCESS) ? 0 : -EIO);\n"
    '\tpr_emerg("[WLAN-TRACE] initWlan after glRegisterBus ret=%d\\n", ret);\n\n'
    "\tif (ret == -EIO) {\n"
    "#if (CFG_CHIP_RESET_SUPPORT)\n"
    "\t\tglResetUninit();\n"
    "#endif\n"
    "\t\tkalUninitIOBuffer();\n"
    "\t\treturn ret;\n"
    "\t}"
)
if "initWlan before glRegisterBus" not in s:
    assert old in s, "gl_init old missing"
    s = s.replace(old, new, 1)

old_exit = '\tDBGLOG(INIT, INFO, "exitWlan\\n");'
new_exit = (
    '\tpr_emerg("[WLAN-TRACE] exitWlan done\\n");\n'
    '\tDBGLOG(INIT, INFO, "exitWlan\\n");'
)
if "exitWlan done" not in s:
    assert old_exit in s, "exitWlan old missing"
    s = s.replace(old_exit, new_exit, 1)

old_fwlog = "\twifi_fwlog_event_func_register(consys_log_event_notification);"
new_fwlog = (
    '\tpr_emerg("[WLAN-TRACE] before fwlog reg\\n");\n'
    "\twifi_fwlog_event_func_register(consys_log_event_notification);\n"
    '\tpr_emerg("[WLAN-TRACE] after fwlog reg\\n");'
)
if "before fwlog reg" not in s:
    assert old_fwlog in s, "fwlog old missing"
    s = s.replace(old_fwlog, new_fwlog, 1)

old_mpu = "\tkalSetEmiMpuProtection(gConEmiPhyBase, WIFI_EMI_MEM_OFFSET,\n\t\t\t       WIFI_EMI_MEM_SIZE, true);"
new_mpu = (
    '\tpr_emerg("[WLAN-TRACE] before initWlan mpu\\n");\n'
    "\tkalSetEmiMpuProtection(gConEmiPhyBase, WIFI_EMI_MEM_OFFSET,\n"
    "\t\t\t       WIFI_EMI_MEM_SIZE, true);\n"
    '\tpr_emerg("[WLAN-TRACE] after initWlan mpu\\n");'
)
if "before initWlan mpu" not in s:
    assert old_mpu in s, "initWlan mpu old missing"
    s = s.replace(old_mpu, new_mpu, 1)

p.write_text(s)

# 3. wlan_lib.c: trace in wlanAdapterStart
p = base / "common/wlan_lib.c"
s = p.read_text()
old_dl = "\t\tu4Status = wlanDownloadFW(prAdapter);"
new_dl = (
    '\t\tpr_emerg("[WLAN-TRACE] before wlanDownloadFW\\n");\n'
    "\t\tu4Status = wlanDownloadFW(prAdapter);\n"
    '\t\tpr_emerg("[WLAN-TRACE] after wlanDownloadFW status=0x%x\\n", u4Status);'
)
if "before wlanDownloadFW" not in s:
    assert old_dl in s, "wlanDownloadFW old missing"
    s = s.replace(old_dl, new_dl, 1)

old_chk = "\t\tu4Status = wlanCheckWifiFunc(prAdapter, TRUE);"
new_chk = (
    '\t\tpr_emerg("[WLAN-TRACE] before wlanCheckWifiFunc\\n");\n'
    "\t\tu4Status = wlanCheckWifiFunc(prAdapter, TRUE);\n"
    '\t\tpr_emerg("[WLAN-TRACE] after wlanCheckWifiFunc status=0x%x\\n", u4Status);'
)
if "before wlanCheckWifiFunc" not in s:
    assert old_chk in s, "wlanCheckWifiFunc old missing"
    s = s.replace(old_chk, new_chk, 1)

old_eco = "\t\twlanSetChipEcoInfo(prAdapter);"
new_eco = (
    '\t\tpr_emerg("[WLAN-TRACE] before wlanSetChipEcoInfo\\n");\n'
    "\t\twlanSetChipEcoInfo(prAdapter);\n"
    '\t\tpr_emerg("[WLAN-TRACE] after wlanSetChipEcoInfo\\n");'
)
if "before wlanSetChipEcoInfo" not in s:
    assert old_eco in s, "wlanSetChipEcoInfo old missing"
    s = s.replace(old_eco, new_eco, 1)

old_own = "\t\tnicpmSetDriverOwn(prAdapter);"
new_own = (
    '\t\tpr_emerg("[WLAN-TRACE] before nicpmSetDriverOwn\\n");\n'
    "\t\tnicpmSetDriverOwn(prAdapter);\n"
    '\t\tpr_emerg("[WLAN-TRACE] after nicpmSetDriverOwn fgIsFwOwn=%d\\n", prAdapter->fgIsFwOwn);'
)
if "before nicpmSetDriverOwn" not in s:
    assert old_own in s, "nicpmSetDriverOwn old missing"
    s = s.replace(old_own, new_own, 1)

p.write_text(s)

# 4. axi.c: trace in mtk_axi_probe / mtk_axi_remove / hifAxiProbe
p = base / "os/linux/hif/axi/axi.c"
s = p.read_text()
if "mtk_axi_remove done" not in s:
    s = s.replace(
        "\tmtk_wcn_wmt_wlan_unreg();\n",
        '\tpr_emerg("[WLAN-TRACE] mtk_axi_remove before unreg\\n");\n\tmtk_wcn_wmt_wlan_unreg();\n\tpr_emerg("[WLAN-TRACE] mtk_axi_remove done\\n");\n',
        1,
    )
if "hifAxiProbe start" not in s:
    s = s.replace(
        "\tASSERT(prPlatDev);\n\n\tDBGLOG(INIT, TRACE, \"driver.name = %s\\n\", prPlatDev->id_entry->name);",
        '\tASSERT(prPlatDev);\n\tpr_emerg("[WLAN-TRACE] hifAxiProbe start\\n");\n\tDBGLOG(INIT, TRACE, "driver.name = %s\\n", prPlatDev->id_entry->name);',
        1,
    )
p.write_text(s)

print("ALL PATCHED CLEANLY")
