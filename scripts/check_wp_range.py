import phone_cmd

script = r'''
echo "=== PARTITION START/SIZE (512B sectors) ==="
printf "%-12s %12s %12s %12s\n" "PART" "START_HEX" "END_HEX" "SIZE_MB"
for p in /sys/block/mmcblk0/mmcblk0p*; do
    n=$(basename "$p")
    s=$(cat "$p/start")
    z=$(cat "$p/size")
    e=$((s + z))
    mb=$((z / 2048))
    case "$n" in
        mmcblk0p30|mmcblk0p35|mmcblk0p36|mmcblk0p37|mmcblk0p38|mmcblk0p39|mmcblk0p40)
            printf "%-12s 0x%08x 0x%08x %8d MB\n" "$n" "$s" "$e" "$mb"
            ;;
    esac
done
echo "=== CHECK /lib/firmware & /var/lib/lxc/android/config ==="
ls -la /lib/firmware/rgx.fw 2>&1
grep binderfs /var/lib/lxc/android/config 2>&1
grep -n "rm -rf" /var/lib/lxc/android/pre-start.sh 2>&1
'''

print(phone_cmd.run(script, timeout=15.0))
