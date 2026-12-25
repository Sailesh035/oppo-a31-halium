#!/usr/bin/env python3
from pathlib import Path

base = Path.home() / "cph2015-build/oppo-a31/vendor/mediatek/kernel_modules/connectivity/wlan/core/gen4m"

# 1. wlan_lib.c: trace inside wlanSendDummyCmd & wlanSendCommand
p = base / "common/wlan_lib.c"
s = p.read_text()
old = (
    "\t\tif (wlanSendCommand(prAdapter,\n"
    "\t\t\t\t    prCmdInfo) != WLAN_STATUS_SUCCESS) {"
)
new = (
    '\t\tpr_emerg("[WLAN-TRACE] dummy before wlanSendCommand\\n"); msleep(40);\n'
    + old
)
if "dummy before wlanSendCommand" not in s:
    assert old in s, "dummy wlanSendCommand missing"
    s = s.replace(old, new, 1)

old_free = "\tcmdBufFreeCmdInfo(prAdapter, prCmdInfo);\n\n\treturn status;"
new_free = (
    '\tpr_emerg("[WLAN-TRACE] dummy before cmdBufFreeCmdInfo\\n"); msleep(40);\n'
    "\tcmdBufFreeCmdInfo(prAdapter, prCmdInfo);\n"
    '\tpr_emerg("[WLAN-TRACE] dummy done status=0x%x\\n", status); msleep(40);\n\n\treturn status;'
)
if "dummy before cmdBufFreeCmdInfo" not in s:
    assert old_free in s, "dummy free missing"
    s = s.replace(old_free, new_free, 1)

p.write_text(s)

# 2. hal_pdma.c: trace inside halWpdmaWriteCmd
p = base / "os/linux/hif/common/hal_pdma.c"
s = p.read_text()
if "linux/delay.h" not in s:
    s = s.replace('#include "precomp.h"', '#include "precomp.h"\n#include <linux/delay.h>', 1)
if "wpdma write cmd enter" not in s:
    old = "\tkalDevRegRead(prGlueInfo, prTxRing->hw_cidx_addr, &prTxRing->TxCpuIdx);"
    new = (
        '\tpr_emerg("[WLAN-TRACE] wpdma write cmd enter port=%u hw_cidx=0x%x total=%u\\n", '
        "u2Port, prTxRing->hw_cidx_addr, u4TotalLen); msleep(40);\n" + old
        + '\n\tpr_emerg("[WLAN-TRACE] wpdma cidx=%u cell=%p\\n", prTxRing->TxCpuIdx, &prTxRing->Cell[prTxRing->TxCpuIdx]); msleep(40);'
    )
    assert old in s, "kalDevRegRead in halWpdmaWriteCmd missing"
    s = s.replace(old, new, 1)

    old2 = "\tif (prMemOps->copyCmd &&"
    new2 = (
        '\tpr_emerg("[WLAN-TRACE] wpdma before copyCmd pTxD=%p dmaVa=%p txd=%p/%u txp=%p/%u\\n", '
        "pTxD, pTxCell->DmaBuf.AllocVa, prCmdInfo->pucTxd, prCmdInfo->u4TxdLen, prCmdInfo->pucTxp, prCmdInfo->u4TxpLen); msleep(40);\n"
        + old2
    )
    assert old2 in s, "copyCmd missing"
    s = s.replace(old2, new2, 1)

    old3 = "\tpTxD->SDPtr0 = (uint64_t)pTxCell->PacketPa & DMA_LOWER_32BITS_MASK;"
    new3 = '\tpr_emerg("[WLAN-TRACE] wpdma after copyCmd, write pTxD pa=0x%llx\\n", (unsigned long long)pTxCell->PacketPa); msleep(40);\n' + old3
    assert old3 in s, "SDPtr0 missing"
    s = s.replace(old3, new3, 1)

    old4 = "\tkalDevRegWrite(prGlueInfo, prTxRing->hw_cidx_addr, prTxRing->TxCpuIdx);"
    new4 = (
        '\tpr_emerg("[WLAN-TRACE] wpdma before kick cidx=%u\\n", prTxRing->TxCpuIdx); msleep(40);\n'
        + old4
        + '\n\tpr_emerg("[WLAN-TRACE] wpdma after kick\\n"); msleep(40);'
    )
    assert old4 in s, "kick missing"
    s = s.replace(old4, new4, 1)
p.write_text(s)

# 3. Also in wlan_lib.c check wlanSendCommand: print before/after nicTxAcquireResource and nicTxCmd
p = base / "common/wlan_lib.c"
s = p.read_text()
if "sendcmd before acquire" not in s:
    old = "\t\trStatus = nicTxAcquireResource(prAdapter, ucTC,"
    new = '\t\tpr_emerg("[WLAN-TRACE] sendcmd before acquire ucTC=%u\\n", ucTC); msleep(40);\n' + old
    assert old in s, "acquire missing"
    s = s.replace(old, new, 1)
    old2 = "\t\trStatus = nicTxCmd(prAdapter, prCmdInfo, ucTC);"
    new2 = (
        '\t\tpr_emerg("[WLAN-TRACE] sendcmd before nicTxCmd\\n"); msleep(40);\n'
        + old2
        + '\n\t\tpr_emerg("[WLAN-TRACE] sendcmd after nicTxCmd status=0x%x\\n", rStatus); msleep(40);'
    )
    assert old2 in s, "nicTxCmd missing"
    s = s.replace(old2, new2, 1)
p.write_text(s)

print("TRACE4 PATCHED CLEANLY")
