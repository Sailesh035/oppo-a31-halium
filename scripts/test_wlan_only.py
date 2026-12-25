import phone_cmd

script = r'''
sync
insmod /lib/modules/oppo/wlan_drv_gen4m.ko 2>&1
echo "WLAN_INSMOD_RC=$?"
sleep 2
lsmod
dmesg | grep -iE "wlan|gen4m|axi|wifi|connac|fw_dl|err|fail" | tail -n 30
'''

print(phone_cmd.run(script, timeout=18.0))
