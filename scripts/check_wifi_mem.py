import phone_cmd

script = r'''
echo "=== CHECK /proc/iomem FOR WIFI/CONSYS/EMI ==="
grep -iE "wifi|consys|emi|wmt|conn|reserved" /proc/iomem 2>&1 | head -n 30
echo "=== CHECK /proc/device-tree/reserved-memory ==="
ls /proc/device-tree/reserved-memory/ 2>&1
for d in /proc/device-tree/reserved-memory/*wifi* /proc/device-tree/reserved-memory/*consys* /proc/device-tree/reserved-memory/*conn*; do
    [ -d "$d" ] && echo "--- $d ---" && hexdump -C "$d/reg" 2>&1
done
echo "=== CHECK /proc/kallsyms FOR gWifiRsvMem / gConEmi / kalSetEmi ==="
grep -iE "gWifiRsvMem|gConEmi|emi_mpu_set|mtk_wcn_wmt_wlan_reg" /proc/kallsyms 2>&1 | head -n 20
'''

print(phone_cmd.run(script, timeout=15.0))
