"""Solve one task:  python main.py palindrome"""
import json
import sys
from pathlib import Path

from agents import build

TASKS = json.loads((Path(__file__).parent / "tasks.json").read_text(encoding="utf-8"))

if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "palindrome"
    if name not in TASKS:
        sys.exit(f"Unknown task. Choose from: {', '.join(TASKS)}")
    result = build().invoke(TASKS[name])
    print(f"\nSolved: {result['passed']} after {result['attempts']} attempt(s)")
