import phone_cmd

script = r'''
echo "=== CHECK display-manager / phosh.service ==="
ls -la /etc/systemd/system/display-manager.service /etc/systemd/system/graphical.target.wants/ /etc/systemd/system/multi-user.target.wants/phosh* 2>&1
systemctl --no-pager is-enabled phosh.service display-manager.service 2>&1
echo "=== CHECK /usr/lib/systemd/system/phosh.service ==="
cat /usr/lib/systemd/system/phosh.service 2>&1 | head -n 30
'''

print(phone_cmd.run(script, timeout=12.0))
