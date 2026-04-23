import os
import subprocess
import sys


def test_recall_agent_command_exists():
    env = os.environ.copy()
    env["PYTHONPATH"] = "/home/westonaaron675/auto-memory/src"
    result = subprocess.run(
        [sys.executable, "-m", "recall_agent", "--help"],
        capture_output=True,
        text=True,
        cwd="/home/westonaaron675/auto-memory",
        env=env,
    )
    assert result.returncode == 0
    assert "recall" in result.stdout.lower()
