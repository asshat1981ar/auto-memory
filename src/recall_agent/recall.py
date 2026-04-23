"""Subprocess wrapper around session-recall CLI."""
from __future__ import annotations
import json
import subprocess
from dataclasses import dataclass


@dataclass
class RecallResult:
    data: dict | list | None
    exit_code: int
    error: str | None = None

    @property
    def ok(self) -> bool:
        return self.exit_code == 0 and self.error is None


class RecallClient:
    def __init__(self, binary: str = "session-recall"):
        self.binary = binary

    def _run(self, *args: str, timeout: int = 30) -> RecallResult:
        cmd = [self.binary, *args]
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
            if proc.returncode != 0:
                return RecallResult(None, proc.returncode, proc.stderr.strip())
            try:
                data = json.loads(proc.stdout) if proc.stdout.strip() else {}
            except json.JSONDecodeError:
                data = {"raw": proc.stdout}
            return RecallResult(data, 0)
        except FileNotFoundError:
            return RecallResult(None, 127, f"{self.binary} not found on PATH")
        except subprocess.TimeoutExpired:
            return RecallResult(None, 124, "command timed out")
        except Exception as e:
            return RecallResult(None, 1, str(e))

    def list_sessions(self, limit: int = 10, days: int | None = None, repo: str | None = None) -> dict:
        args = ["list", "--json", "--limit", str(limit)]
        if days:
            args.extend(["--days", str(days)])
        if repo:
            args.extend(["--repo", repo])
        return self._run(*args).data or {}

    def files(self, limit: int = 10, days: int | None = None, repo: str | None = None) -> dict:
        args = ["files", "--json", "--limit", str(limit)]
        if days:
            args.extend(["--days", str(days)])
        if repo:
            args.extend(["--repo", repo])
        return self._run(*args).data or {}

    def search(self, query: str, limit: int = 5, days: int | None = None, repo: str | None = None) -> dict:
        args = ["search", query, "--json", "--limit", str(limit)]
        if days:
            args.extend(["--days", str(days)])
        if repo:
            args.extend(["--repo", repo])
        return self._run(*args).data or {}

    def show(self, session_id: str, full: bool = False, turns: int | None = None) -> dict:
        args = ["show", session_id, "--json"]
        if full:
            args.append("--full")
        if turns is not None:
            args.extend(["--turns", str(turns)])
        return self._run(*args).data or {}

    def health(self) -> dict | list:
        return self._run("health", "--json").data or {}

    def schema_check(self) -> dict:
        r = self._run("schema-check", "--json")
        return {"ok": r.ok, "data": r.data, "error": r.error}

    def checkpoints(self, limit: int = 10, days: int | None = None, repo: str | None = None) -> dict:
        args = ["checkpoints", "--json", "--limit", str(limit)]
        if days:
            args.extend(["--days", str(days)])
        if repo:
            args.extend(["--repo", repo])
        return self._run(*args).data or {}