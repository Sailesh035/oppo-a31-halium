import phone_cmd

script = r'''
echo "=== PSTORE ==="
ls -la /sys/fs/pstore/ 2>&1
for f in /sys/fs/pstore/*; do
    [ -f "$f" ] && echo "--- $f ---" && tail -n 80 "$f"
done
echo "=== /proc/last_kmsg ==="
ls -la /proc/last_kmsg 2>&1
[ -r /proc/last_kmsg ] && tail -n 80 /proc/last_kmsg
'''

print(phone_cmd.run(script, timeout=15.0))
