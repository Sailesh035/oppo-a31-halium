import phone_cmd

script = r'''
sync
python3 -c 'import ctypes; libc=ctypes.CDLL(None); libc.syscall(142, 0xfee1dead, 672274793, 0xa1b2c3d4, b"bootloader")'
'''
print(phone_cmd.run(script, timeout=5.0))
