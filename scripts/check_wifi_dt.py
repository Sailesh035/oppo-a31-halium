import phone_cmd

script = r'''
python3 - <<'PY'
import pathlib, struct
for d in ["wifi-reserve-memory", "consys-reserve-memory"]:
    p = pathlib.Path("/proc/device-tree/reserved-memory") / d
    print(d, list(x.name for x in p.iterdir()))
    for k in ["reg", "size", "alloc-ranges", "alignment", "compatible"]:
        f = p / k
        if f.exists():
            print(" ", k, f.read_bytes().hex())
PY
echo "=== CHECK /proc/sys/kernel/panic* ==="
head -n 1 /proc/sys/kernel/panic /proc/sys/kernel/panic_on_oops 2>&1
'''

print(phone_cmd.run(script, timeout=15.0))
