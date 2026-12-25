import phone_cmd
import pathlib, re

sh = pathlib.Path(r"C:\Users\Unrealmac\source\repos\oppo-a31-halium\scripts\make_droidian_boot.sh").read_text(encoding="utf-8").replace("\r\n", "\n")
m = re.search(r"cat > \"\$STAGE_DIR/init\" <<'EOF'\n(.*?)\nEOF\n", sh, re.S)
init_src = m.group(1)

cmd = "cat > /tmp/test_init.sh <<'__END_TEST__'\n" + init_src + "\n__END_TEST__\nsh -n /tmp/test_init.sh && echo INIT_SYNTAX_OK || echo INIT_SYNTAX_ERR\n"
print(phone_cmd.run(cmd, timeout=8.0))
