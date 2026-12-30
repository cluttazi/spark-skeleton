#!/usr/bin/env python3
"""Puts spark_skeleton.py and its checksum into PROMPT.md. Run it after each change of the program."""
import hashlib, re
from pathlib import Path

here = Path(__file__).resolve().parent
program = (here / "spark_skeleton.py").read_bytes().decode("utf-8")
prompt = (here / "PROMPT.md").read_bytes().decode("utf-8")
prompt = prompt[:prompt.index("\nBEGIN PROGRAM\n") + 1] + "BEGIN PROGRAM\n" + program + "END PROGRAM\n"
prompt, n = re.subn(r"(?m)^`[0-9a-f]{64}`$", f"`{hashlib.sha256(program.encode()).hexdigest()}`", prompt)
assert n == 1, "the prompt must have exactly one checksum"
(here / "PROMPT.md").write_bytes(prompt.encode("utf-8"))
