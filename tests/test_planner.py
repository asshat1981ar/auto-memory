import sys
sys.path.insert(0, "src")

from recall_agent.planner import ActionPlan, TierSelector


def test_low_effort_requires_only_list():
    selector = TierSelector()
    plan = selector.plan("fix the bug we worked on yesterday")
    assert len(plan.actions) >= 1
    assert any(a.command == "list" for a in plan.actions)


def test_investigation_triggers_search():
    selector = TierSelector()
    plan = selector.plan("find where we left off on the auth refactor")
    assert any(a.command == "search" for a in plan.actions)


def test_plan_has_intent():
    selector = TierSelector()
    plan = selector.plan("check the token refresh issue")
    assert plan.intent is not None
    assert len(plan.intent) > 0


def test_files_pattern_matches():
    selector = TierSelector()
    plan = selector.plan("which files were changed in the last session")
    assert any(a.command == "files" for a in plan.actions)


def test_health_pattern_matches():
    selector = TierSelector()
    plan = selector.plan("verify the recall schema is healthy")
    assert any(a.command == "health" for a in plan.actions)


def test_priority_ordering():
    selector = TierSelector()
    plan = selector.plan("find the bug from yesterday")
    priorities = [a.priority for a in plan.actions]
    assert priorities == sorted(priorities)