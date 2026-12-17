"""Run generated code in a separate process, only after you approve it.

This is NOT a security sandbox: approved code has your user permissions.
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path


def approve(code):
    print("\n----- Generated code -----\n" + code + "\n--------------------------")
    return input("Run this code on your computer? [y/N] ").strip().lower() == "y"


def run_tests(code, tests, timeout=15):
    with tempfile.TemporaryDirectory() as folder:
        Path(folder, "test_solution.py").write_text(code + "\n\n" + tests, encoding="utf-8")
        env = {k: v for k, v in os.environ.items() if k in ("SYSTEMROOT", "PATH", "TEMP", "TMP")}
        try:
            result = subprocess.run(
                [sys.executable, "-I", "test_solution.py"], cwd=folder, env=env,
                capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)
        except subprocess.TimeoutExpired:
            return False, f"Timed out after {timeout} seconds."
        return result.returncode == 0, (result.stdout + result.stderr)[-2000:]
