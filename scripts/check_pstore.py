import socket, time

s = socket.create_connection(("192.168.2.15", 23), timeout=5.0)
s.settimeout(3.0)
time.sleep(0.5)
s.sendall(b"uname -a; cat /proc/cmdline; ls -la /sys/fs/pstore/ 2>&1; head -n 60 /sys/fs/pstore/* 2>&1 | tail -n 60; echo __END__\n")
buf = b""
while True:
    try:
        chunk = s.recv(4096)
        if not chunk:
            break
        buf += chunk
        if b"__END__" in buf and buf.count(b"__END__") >= 2:
            break
    except socket.timeout:
        break
s.close()
print(buf.decode("utf-8", errors="replace"))
