"""Session diffing -- what changed between two sessions."""
from __future__ import annotations


class SessionDiff:
    @staticmethod
    def compute_file_diff(session1_files: list[str], session2_files: list[str]) -> dict:
        s1_set = set(session1_files)
        s2_set = set(session2_files)
        return {
            "added": sorted(list(s2_set - s1_set)),
            "removed": sorted(list(s1_set - s2_set)),
            "common": sorted(list(s1_set & s2_set)),
        }

    @staticmethod
    def diff_sessions(session1_data: dict, session2_data: dict) -> dict:
        s1_turns = session1_data.get("turns_count", 0)
        s2_turns = session2_data.get("turns_count", 0)
        s1_files = [f.get("file_path", "") for f in session1_data.get("files", [])]
        s2_files = [f.get("file_path", "") for f in session2_data.get("files", [])]
        file_diff = SessionDiff.compute_file_diff(s1_files, s2_files)
        return {
            "session1_id": session1_data.get("id", "")[:8],
            "session2_id": session2_data.get("id", "")[:8],
            "turn_delta": s2_turns - s1_turns,
            "file_diff": file_diff,
        }
