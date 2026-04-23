"""recall-agent persistent state -- goal tracking across sessions."""
from __future__ import annotations
import json
import uuid
import datetime
from dataclasses import dataclass, field, asdict
from enum import Enum
from pathlib import Path


class GoalStatus(Enum):
    ACTIVE = "active"
    DONE = "done"
    BLOCKED = "blocked"
    CANCELLED = "cancelled"


@dataclass
class Goal:
    id: str
    title: str
    status: str = GoalStatus.ACTIVE.value
    priority: str = "medium"
    created_at: str = ""
    updated_at: str = ""
    session_id: str = ""
    notes: list = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


DEFAULT_STATE = {
    "version": 1,
    "goals": [],
    "active_goal_id": None,
    "last_session_id": None,
}


class AgentState:
    def __init__(self, state_dir: str | None = None):
        if state_dir is None:
            state_dir = str(Path.home() / ".recall-agent")
        self.state_dir = Path(state_dir)
        self.state_file = self.state_dir / "state.json"
        self._load()

    def _load(self) -> None:
        if self.state_file.exists():
            try:
                with open(self.state_file) as f:
                    raw = json.load(f)
            except (json.JSONDecodeError, IOError):
                raw = DEFAULT_STATE.copy()
        else:
            raw = DEFAULT_STATE.copy()
        self.version = raw.get("version", 1)
        self.goals = raw.get("goals", [])
        self.active_goal_id = raw.get("active_goal_id")
        self.last_session_id = raw.get("last_session_id")

    def save(self) -> None:
        self.state_dir.mkdir(parents=True, exist_ok=True)
        raw = {
            "version": self.version,
            "goals": self.goals,
            "active_goal_id": self.active_goal_id,
            "last_session_id": self.last_session_id,
        }
        with open(self.state_file, "w") as f:
            json.dump(raw, f, indent=2)

    def add_goal(self, title: str, priority: str = "medium") -> str:
        gid = uuid.uuid4().hex[:12]
        now = datetime.datetime.now().isoformat()
        self.goals.append(Goal(
            id=gid, title=title, status=GoalStatus.ACTIVE.value,
            priority=priority, created_at=now, updated_at=now
        ).to_dict())
        if self.active_goal_id is None:
            self.active_goal_id = gid
        self.save()
        return gid

    def complete_goal(self, gid: str) -> None:
        for g in self.goals:
            if g["id"] == gid:
                g["status"] = GoalStatus.DONE.value
                g["updated_at"] = datetime.datetime.now().isoformat()
                break
        if self.active_goal_id == gid:
            self.active_goal_id = None
        self.save()

    def get_goal(self, gid: str) -> dict | None:
        for g in self.goals:
            if g["id"] == gid:
                return g
        return None

    def get_active_goal(self) -> dict | None:
        if self.active_goal_id:
            return self.get_goal(self.active_goal_id)
        for g in self.goals:
            if g["status"] == GoalStatus.ACTIVE.value:
                return g
        return None

    def set_active_goal(self, gid: str) -> None:
        self.active_goal_id = gid
        self.save()

    def list_goals(self, include_done: bool = False) -> list[dict]:
        if include_done:
            return self.goals
        return [g for g in self.goals if g["status"] == GoalStatus.ACTIVE.value]

    def add_note(self, gid: str, note: str) -> None:
        for g in self.goals:
            if g["id"] == gid:
                g.setdefault("notes", []).append(note)
                g["updated_at"] = datetime.datetime.now().isoformat()
                break
