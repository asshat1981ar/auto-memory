"""recall-agent core autonomous loop."""
from __future__ import annotations
from dataclasses import dataclass
from recall_agent.recall import RecallClient
from recall_agent.state import AgentState
from recall_agent.planner import TierSelector, ActionPlan


@dataclass
class AgentResult:
    goal: str
    plan: ActionPlan
    recall_results: list
    summary: str
    ok: bool


class RecallAgent:
    def __init__(self, state: AgentState | None = None, selector: TierSelector | None = None):
        self.state = state or AgentState()
        self.selector = selector or TierSelector()
        self.recall = RecallClient()

    def interpret_goal(self, goal: str) -> ActionPlan:
        return self.selector.plan(goal)

    def execute_plan(self, plan: ActionPlan, dry_run: bool = False) -> list[dict]:
        # Map planner command names to RecallClient method names
        cmd_map = {
            "list": "list_sessions",
            "files": "files",
            "search": "search",
            "show": "show",
            "health": "health",
            "checkpoints": "checkpoints",
        }
        results = []
        for action in sorted(plan.actions, key=lambda a: a.priority):
            args = self._substitute_args(action.args, results)
            method_name = cmd_map.get(action.command, action.command)
            method = getattr(self.recall, method_name, None)
            if method is None:
                results.append({"error": f"unknown command: {action.command}"})
                continue
            try:
                result = method(*args) if args else method()
            except Exception as e:
                results.append({"command": action.command, "error": str(e)})
                continue
            results.append({"command": action.command, "args": args, "data": result, "reason": action.reason})
        return results

    def _substitute_args(self, args: list[str], prior_results: list[dict]) -> list[str]:
        substituted = []
        for arg in args:
            if arg == "{session_id}":
                substituted.append(self._extract_session_id(prior_results) or "")
            else:
                substituted.append(arg)
        return substituted

    def _extract_session_id(self, results: list[dict]) -> str | None:
        for r in results:
            data = r.get("data", {})
            if isinstance(data, dict):
                sessions = data.get("sessions", [])
                if sessions:
                    sid = sessions[0].get("id_full") or sessions[0].get("id")
                    return sid or None
        return None

    def run(self, goal: str, dry_run: bool = False) -> AgentResult:
        gid = self.state.add_goal(goal)
        plan = self.interpret_goal(goal)

        if dry_run:
            return AgentResult(
                goal=goal,
                plan=plan,
                recall_results=[],
                summary=f"[DRY RUN] Would execute {len(plan.actions)} recall actions",
                ok=True,
            )

        results = self.execute_plan(plan)
        summary = self._summarize_results(results)
        self.state.add_note(gid, summary)
        self.state.save()

        return AgentResult(
            goal=goal,
            plan=plan,
            recall_results=results,
            summary=summary,
            ok=True,
        )

    def _summarize_results(self, results: list[dict]) -> str:
        lines = []
        for r in results:
            cmd = r.get("command", "?")
            data = r.get("data", {})
            if cmd == "list":
                sessions = data.get("sessions", [])
                lines.append(f"Recent sessions ({len(sessions)}):")
                for s in sessions[:3]:
                    lines.append(f"  - [{s.get('date', '?')}] {s.get('summary', '')[:80]}")
            elif cmd == "files":
                files = data.get("recent_files", [])
                lines.append(f"Recent files ({len(files)}):")
                for f in files[:5]:
                    lines.append(f"  - {f.get('file_path', '?')} ({f.get('tool_name', '?')})")
            elif cmd == "search":
                hits = data.get("results", [])
                lines.append(f"Search hits ({len(hits)}):")
                for h in hits[:3]:
                    lines.append(f"  - [{h.get('date', '?')}] {h.get('summary', '')[:60]}")
            elif cmd == "health":
                lines.append("Health check passed")
            elif "error" in r:
                lines.append(f"Error in {cmd}: {r['error']}")
        return "\n".join(lines) if lines else "No results"