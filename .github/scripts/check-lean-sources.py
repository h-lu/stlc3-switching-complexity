"""Fail CI on malformed Comparator entrypoints or unsupported Lean sources."""

import json
from pathlib import Path
import subprocess

config = json.loads(Path("comparator.json").read_text())
roots = [Path(config[key].replace(".", "/") + ".lean")
         for key in ("challenge_module", "solution_module")]
tracked = {
    Path(path.decode())
    for path in subprocess.check_output(["git", "ls-files", "-z", "--", "*.lean"]).split(b"\0")
    if path
}
assert all(root in tracked for root in roots) and roots[0] != roots[1], "Invalid Comparator roots"

for path in sorted(tracked):
    assert not path.is_symlink(), f"{path}: symbolic link"
    raw = path.read_bytes()
    lines = raw.decode("utf-8").splitlines()
    assert len(lines) <= 10_000, f"{path}: too many lines"
    first_line = next((line.strip() for line in lines if line.strip()), "")
    if path.name != "lakefile.lean":
        assert first_line == "module", f"{path}: missing module header"
    if path == roots[0]:
        assert len(lines) <= 1_000 and len(raw) <= 100 * 1024, f"{path}: challenge exceeds size limits"
print(f"Checked {len(tracked)} tracked Lean sources and both Comparator entrypoints.")
