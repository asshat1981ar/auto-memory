import sys
import tempfile
sys.path.insert(0, "src")

from recall_agent.agent import RecallAgent
from recall_agent.state import AgentState
from recall_agent.planner import TierSelector


def test_agent_initializes():
    with tempfile.TemporaryDirectory() as tmpdir:
        state = AgentState(state_dir=tmpdir)
        selector = TierSelector()
        agent = RecallAgent(state=state, selector=selector)
        assert agent.state is not None
        assert agent.selector is not None


def test_agent_interprets_goal():
    with tempfile.TemporaryDirectory() as tmpdir:
        state = AgentState(state_dir=tmpdir)
        selector = TierSelector()
        agent = RecallAgent(state=state, selector=selector)
        plan = agent.interpret_goal("fix the bug from yesterday")
        assert plan is not None
        assert len(plan.actions) > 0


def test_agent_dry_run_works():
    with tempfile.TemporaryDirectory() as tmpdir:
        state = AgentState(state_dir=tmpdir)
        selector = TierSelector()
        agent = RecallAgent(state=state, selector=selector)
        result = agent.run("test goal", dry_run=True)
        assert result.ok is True
        assert "[DRY RUN]" in result.summary
        assert len(result.plan.actions) > 0


def test_agent_run_creates_goal():
    with tempfile.TemporaryDirectory() as tmpdir:
        state = AgentState(state_dir=tmpdir)
        selector = TierSelector()
        agent = RecallAgent(state=state, selector=selector)
        initial_count = len(state.list_goals())
        result = agent.run("test goal", dry_run=False)
        assert result.ok is True
        goals = state.list_goals()
        # Should have one more goal than before
        assert len(goals) == initial_count + 1
        # The newest goal should be our test goal
        assert any(g["title"] == "test goal" for g in goals)