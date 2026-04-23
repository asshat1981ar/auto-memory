import json
import os
import tempfile
from pathlib import Path
from recall_agent.state import AgentState, GoalStatus


def test_state_creates_file():
    with tempfile.TemporaryDirectory() as tmpdir:
        state = AgentState(state_dir=tmpdir)
        state.save()
        assert Path(tmpdir, "state.json").exists()


def test_add_goal():
    with tempfile.TemporaryDirectory() as tmpdir:
        state = AgentState(state_dir=tmpdir)
        initial_count = len(state.goals)
        gid = state.add_goal("Fix auth bug", "high")
        assert gid is not None
        assert len(state.goals) == initial_count + 1
        assert any(g["title"] == "Fix auth bug" for g in state.goals)


def test_complete_goal():
    with tempfile.TemporaryDirectory() as tmpdir:
        state = AgentState(state_dir=tmpdir)
        gid = state.add_goal("Test goal")
        state.complete_goal(gid)
        goal = state.get_goal(gid)
        assert goal["status"] == GoalStatus.DONE.value


def test_list_goals_excludes_done_by_default():
    with tempfile.TemporaryDirectory() as tmpdir:
        state = AgentState(state_dir=tmpdir)
        gid_active = state.add_goal("Active task")
        gid_done = state.add_goal("Done task")
        state.complete_goal(gid_done)
        goals = state.list_goals(include_done=False)
        # Verify the done goal is NOT in the list
        assert gid_done not in [g["id"] for g in goals]
        # Verify the active goal IS in the list
        assert gid_active in [g["id"] for g in goals]


def test_get_active_goal_returns_first_active():
    with tempfile.TemporaryDirectory() as tmpdir:
        state = AgentState(state_dir=tmpdir)
        gid = state.add_goal("Task 1")
        state.add_goal("Task 2")
        active = state.get_active_goal()
        assert active is not None
        assert active["id"] == gid
