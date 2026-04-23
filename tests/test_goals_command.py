import subprocess
import sys


def test_goals_command_runs():
    result = subprocess.run(
        [sys.executable, "-m", "recall_agent", "goals"],
        capture_output=True,
        text=True,
        cwd="/home/westonaaron675/auto-memory",
        env={**subprocess.os.environ, "PYTHONPATH": "src"},
    )
    assert result.returncode == 0


def test_status_command_runs():
    result = subprocess.run(
        [sys.executable, "-m", "recall_agent", "status"],
        capture_output=True,
        text=True,
        cwd="/home/westonaaron675/auto-memory",
        env={**subprocess.os.environ, "PYTHONPATH": "src"},
    )
    assert result.returncode == 0


def test_goals_json_flag():
    result = subprocess.run(
        [sys.executable, "-m", "recall_agent", "goals", "--json"],
        capture_output=True,
        text=True,
        cwd="/home/westonaaron675/auto-memory",
        env={**subprocess.os.environ, "PYTHONPATH": "src"},
    )
    assert result.returncode == 0
    # Should be valid JSON
    import json
    data = json.loads(result.stdout)
    assert isinstance(data, list)
