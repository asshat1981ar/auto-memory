import sys
sys.path.insert(0, "src")

from recall_agent.diff import SessionDiff


def test_diff_identifies_changed_files():
    diff = SessionDiff.compute_file_diff(
        ["a.py", "b.py", "c.py"],
        ["a.py", "b.py", "d.py"]
    )
    assert "c.py" in diff["removed"]
    assert "d.py" in diff["added"]
    assert "a.py" in diff["common"]
    assert "b.py" in diff["common"]


def test_diff_sessions_computes_turn_delta():
    s1 = {"id": "abc123", "turns_count": 10, "files": []}
    s2 = {"id": "def456", "turns_count": 15, "files": []}
    diff = SessionDiff.diff_sessions(s1, s2)
    assert diff["turn_delta"] == 5
    assert diff["session1_id"] == "abc123"
    assert diff["session2_id"] == "def456"


def test_diff_sessions_extracts_files():
    s1 = {"id": "abc", "turns_count": 5, "files": [{"file_path": "x.py"}, {"file_path": "y.py"}]}
    s2 = {"id": "def", "turns_count": 5, "files": [{"file_path": "x.py"}, {"file_path": "z.py"}]}
    diff = SessionDiff.diff_sessions(s1, s2)
    assert diff["file_diff"]["added"] == ["z.py"]
    assert diff["file_diff"]["removed"] == ["y.py"]
    assert diff["file_diff"]["common"] == ["x.py"]


def test_compute_file_diff_handles_empty():
    diff = SessionDiff.compute_file_diff([], [])
    assert diff["added"] == []
    assert diff["removed"] == []
    assert diff["common"] == []
