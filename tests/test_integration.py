import subprocess
import sys


def test_recall_agent_full_loop():
    env = {**subprocess.os.environ, "PYTHONPATH": "src"}

    # Goals command - should work with no goals
    r1 = subprocess.run(
        [sys.executable, "-m", "recall_agent", "goals"],
        capture_output=True,
        text=True,
        cwd="/home/westonaaron675/auto-memory",
        env=env,
    )
    assert r1.returncode == 0

    # Run with a goal (dry run)
    r2 = subprocess.run(
        [sys.executable, "-m", "recall_agent", "run", "check current project state", "--dry-run"],
        capture_output=True,
        text=True,
        cwd="/home/westonaaron675/auto-memory",
        env=env,
    )
    assert r2.returncode == 0
    assert "[DRY RUN]" in r2.stdout

    # Status check
    r3 = subprocess.run(
        [sys.executable, "-m", "recall_agent", "status"],
        capture_output=True,
        text=True,
        cwd="/home/westonaaron675/auto-memory",
        env=env,
    )
    assert r3.returncode == 0

    # Goals with --all should show the newly created goal
    r4 = subprocess.run(
        [sys.executable, "-m", "recall_agent", "goals", "--all"],
        capture_output=True,
        text=True,
        cwd="/home/westonaaron675/auto-memory",
        env=env,
    )
    assert r4.returncode == 0


def test_help_command():
    env = {**subprocess.os.environ, "PYTHONPATH": "src"}
    result = subprocess.run(
        [sys.executable, "-m", "recall_agent", "--help"],
        capture_output=True,
        text=True,
        cwd="/home/westonaaron675/auto-memory",
        env=env,
    )
    assert result.returncode == 0
    assert "recall" in result.stdout.lower()
