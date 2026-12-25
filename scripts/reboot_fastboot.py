import phone_cmd
print(phone_cmd.run("reboot bootloader || systemctl reboot --firmware-setup || echo REBOOT_CMD_FAILED", timeout=5.0))
