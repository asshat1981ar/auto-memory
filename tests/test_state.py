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
        gid = state.add_goal("Fix auth bug", "high")
        assert gid is not None
        assert len(state.goals) == 1
        assert state.goals[0]["title"] == "Fix auth bug"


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
        gid = state.add_goal("Active task")
        gid2 = state.add_goal("Done task")
        state.complete_goal(gid2)
        goals = state.list_goals(include_done=False)
        assert len(goals) == 1
        assert goals[0]["title"] == "Active task"


def test_get_active_goal_returns_first_active():
    with tempfile.TemporaryDirectory() as tmpdir:
        state = AgentState(state_dir=tmpdir)
        gid = state.add_goal("Task 1")
        state.add_goal("Task 2")
        active = state.get_active_goal()
        assert active is not None
        assert active["id"] == gid
