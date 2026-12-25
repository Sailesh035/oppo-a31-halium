#!/usr/bin/env python3
import re
import subprocess
import sys
from pathlib import Path

scripts = Path("/mnt/c/Users/Unrealmac/source/repos/oppo-a31-halium/scripts")
sys.path.insert(0, str(scripts))
import patch_boot_init  # noqa: E402

init_bytes = patch_boot_init.extract_init_from_sh(scripts / "make_droidian_boot.sh")
p = Path("/tmp/chk_init.sh")
p.write_bytes(init_bytes)
subprocess.run(["sh", "-n", str(p)], check=True)
print("INIT_SH_OK", len(init_bytes), "bytes")

text = init_bytes.decode("utf-8")
for tag in ("CONNSH", "DATASH", "MNT", "ENTRY"):
    m = re.search(rf"<<'{tag}'\n(.*?)\n{tag}\n", text, re.S)
    assert m, f"missing heredoc {tag}"
    tp = Path(f"/tmp/chk_{tag}.sh")
    tp.write_text(m.group(1) + "\n")
    subprocess.run(["sh", "-n", str(tp)], check=True)
    print(f"{tag}_SH_OK", len(m.group(1)), "bytes")

for tag in ("TOUCHPY", "HWBPY", "PWRPY"):
    m = re.search(rf"<<'{tag}'\n(.*?)\n{tag}\n", text, re.S)
    assert m, f"missing heredoc {tag}"
    tp = Path(f"/tmp/chk_{tag}.py")
    tp.write_text(m.group(1) + "\n")
    subprocess.run(["python3", "-m", "py_compile", str(tp)], check=True)
    print(f"{tag}_PY_OK", len(m.group(1)), "bytes")
