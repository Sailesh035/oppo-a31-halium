#!/usr/bin/env bash
# Check a merged Oppo A31 kernel .config against Halium's check-kernel-config.
# Usage: bash halium-10/scripts/check_h10_kernel.sh [path/to/.config]
set -euo pipefail

CFG="${1:-$HOME/cph2015-halium/out/.config}"
if [ ! -f "$CFG" ]; then
    echo "Config not found: $CFG" >&2
    exit 1
fi

TMP_CHECK="$(mktemp)"
trap 'rm -f "$TMP_CHECK"' EXIT

curl -fsSL https://raw.githubusercontent.com/Halium/halium-boot/master/check-kernel-config -o "$TMP_CHECK"
echo "=== Running Halium check-kernel-config on $CFG ==="
bash "$TMP_CHECK" "$CFG" || true

echo "=== Key Halium 10 / Android 10 BPF & I/O flags ==="
grep -E 'CONFIG_(BPF|BPF_SYSCALL|BPF_JIT|CGROUP_BPF|NETFILTER_XT_MATCH_BPF|NET_CLS_BPF|NET_ACT_BPF|NETFILTER_XT_TARGET_CHECKSUM|ANDROID_LOW_MEMORY_KILLER|DEFAULT_IOSCHED|RT_GROUP_SCHED|FW_LOADER_USER_HELPER|SECURITY_APPARMOR|ANDROID_BINDER_DEVICES)=' "$CFG" || true
