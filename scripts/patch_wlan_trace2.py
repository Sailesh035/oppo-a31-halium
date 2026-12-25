#!/usr/bin/env python3
from pathlib import Path

base = Path.home() / "cph2015-build/oppo-a31/vendor/mediatek/kernel_modules/connectivity/wlan/core/gen4m"

p = base / "common/wlan_lib.c"
s = p.read_text()
reps = [
    (
        "\t\t\twlanQueryNicResourceInformation(prAdapter);",
        '\t\t\tpr_emerg("[WLAN-TRACE] step 2 QueryNicRes\\n");\n\t\t\twlanQueryNicResourceInformation(prAdapter);',
    ),
    (
        "\t\t\twlanSendDummyCmd(prAdapter, TRUE);",
        '\t\t\tpr_emerg("[WLAN-TRACE] step 2.9 DummyCmd\\n");\n\t\t\twlanSendDummyCmd(prAdapter, TRUE);',
    ),
    (
        "\t\t\tif (prAdapter->chip_info->isNicCapV1)\n\t\t\t\twlanQueryNicCapability(prAdapter);",
        '\t\t\tpr_emerg("[WLAN-TRACE] step 3 NicCapV1=%d\\n", prAdapter->chip_info->isNicCapV1);\n\t\t\tif (prAdapter->chip_info->isNicCapV1)\n\t\t\t\twlanQueryNicCapability(prAdapter);',
    ),
    (
        "\t\t\twlanQueryNicCapabilityV2(prAdapter);",
        '\t\t\tpr_emerg("[WLAN-TRACE] step 4 NicCapV2\\n");\n\t\t\twlanQueryNicCapabilityV2(prAdapter);',
    ),
    (
        "\t\t\twlanUpdateNicResourceInformation(prAdapter);",
        '\t\t\tpr_emerg("[WLAN-TRACE] step 5 UpdateNicRes\\n");\n\t\t\twlanUpdateNicResourceInformation(prAdapter);',
    ),
    (
        "\t\t\twlanPrintVersion(prAdapter);",
        '\t\t\tpr_emerg("[WLAN-TRACE] step 5b PrintVer\\n");\n\t\t\twlanPrintVersion(prAdapter);',
    ),
    (
        "\t\t\twlanUpdateBasicConfig(prAdapter);",
        '\t\t\tpr_emerg("[WLAN-TRACE] step 6 BasicCfg\\n");\n\t\t\twlanUpdateBasicConfig(prAdapter);',
    ),
    (
        "\t\t\twlanUpdateNetworkAddress(prAdapter);",
        '\t\t\tpr_emerg("[WLAN-TRACE] step 7 NetAddr\\n");\n\t\t\twlanUpdateNetworkAddress(prAdapter);',
    ),
    (
        "\t\t\tnicApplyNetworkAddress(prAdapter);",
        '\t\t\tpr_emerg("[WLAN-TRACE] step 8 ApplyNetAddr\\n");\n\t\t\tnicApplyNetworkAddress(prAdapter);',
    ),
    (
        "\t\t\tkalIndicateStatusAndComplete(prAdapter->prGlueInfo,",
        '\t\t\tpr_emerg("[WLAN-TRACE] step 9 Indicate\\n");\n\t\t\tkalIndicateStatusAndComplete(prAdapter->prGlueInfo,',
    ),
    (
        "\t\t\trlmDomainSendInfoToFirmware(prAdapter);",
        '\t\t\tpr_emerg("[WLAN-TRACE] step 10 Domain\\n");\n\t\t\trlmDomainSendInfoToFirmware(prAdapter);',
    ),
    (
        "\t\tRECLAIM_POWER_CONTROL_TO_PM(prAdapter, FALSE);",
        '\t\tpr_emerg("[WLAN-TRACE] step 11 ReclaimPM\\n");\n\t\tRECLAIM_POWER_CONTROL_TO_PM(prAdapter, FALSE);\n\t\tpr_emerg("[WLAN-TRACE] step 12 AfterReclaimPM\\n");',
    ),
]
for old, new in reps:
    if new.splitlines()[0].strip() not in s:
        assert old in s, f"missing: {old}"
        s = s.replace(old, new, 1)
p.write_text(s)

p = base / "os/linux/hif/axi/axi.c"
s = p.read_text()
if "CSRBaseAddress=%p" not in s:
    old = '\tDBGLOG(INIT, INFO, "CSRBaseAddress:0x%lX ioremap region 0x%X @ 0x%lX\\n",'
    new = (
        '\tpr_emerg("[WLAN-TRACE] CSRBaseAddress=%p size=0x%x pa=0x%llx\\n", '
        "CSRBaseAddress, g_u4CsrSize, (unsigned long long)g_u8CsrOffset);\n" + old
    )
    assert old in s, "CSRBaseAddress DBGLOG missing"
    s = s.replace(old, new, 1)
    p.write_text(s)

p = base / "chips/common/fw_dl.c"
s = p.read_text()
if "wlanCheckWifiFunc ok" not in s:
    old = "\tif (wlanGetConnacTailerInfo(prAdapter, prFwBuffer, u4FwSize,"
    new = '\tpr_emerg("[WLAN-TRACE] fw buf=%p size=0x%x\\n", prFwBuffer, u4FwSize);\n' + old
    if old in s:
        s = s.replace(old, new, 1)
        p.write_text(s)

print("TRACE2 PATCHED CLEANLY")
