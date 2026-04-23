"""recall-agent CLI -- autonomous memory-first agent."""
import argparse
import sys
from .agent import RecallAgent
from .recall import RecallClient
from .state import AgentState


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="recall-agent",
        description="Memory-first autonomous agent powered by session-recall",
    )
    sub = parser.add_subparsers(dest="command")
    p_run = sub.add_parser("run", help="Run agent with a goal")
    p_run.add_argument("goal", help="Natural language goal")
    p_run.add_argument("--dry-run", action="store_true")
    p_status = sub.add_parser("status", help="Show current goal state")
    p_status.add_argument("--json", action="store_true")
    p_goals = sub.add_parser("goals", help="List tracked goals")
    p_goals.add_argument("--all", action="store_true")
    p_goals.add_argument("--json", action="store_true")
    p_diff = sub.add_parser("diff", help="Diff two sessions")
    p_diff.add_argument("session1_id", help="First session ID")
    p_diff.add_argument("session2_id", help="Second session ID")
    p_diff.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(0)
    if args.command == "run":
        state = AgentState()
        agent = RecallAgent(state=state)
        result = agent.run(args.goal, dry_run=args.dry_run)
        print(result.summary)
        sys.exit(0 if result.ok else 1)
    elif args.command == "goals":
        recall = RecallClient()
        state = AgentState()
        goals = state.list_goals(include_done=getattr(args, "all", False))
        if args.json:
            import json
            print(json.dumps(goals, indent=2))
        else:
            for g in goals:
                marker = "[x]" if g["status"] == "done" else "[ ]"
                print(f"{marker} [{g['id'][:8]}] {g['title']} ({g['status']})")
        sys.exit(0)

    elif args.command == "status":
        recall = RecallClient()
        state = AgentState()
        active = state.get_active_goal()
        health = recall.health()
        if args.json:
            import json
            print(json.dumps({"active_goal": active, "health": health}, indent=2, default=str))
        else:
            print("=== recall-agent status ===")
            if active:
                print(f"Active goal: {active['title']} [{active['id'][:8]}]")
            else:
                print("No active goal.")
            if isinstance(health, list):
                print(f"Recall health: {len(health)} dimensions OK")
            elif isinstance(health, dict):
                dims = health.get("dimensions", [])
                print(f"Recall health: {len(dims)} dimensions")
        sys.exit(0)

    elif args.command == "diff":
        from .diff import SessionDiff
        recall = RecallClient()
        s1 = recall.show(args.session1_id, full=True)
        s2 = recall.show(args.session2_id, full=True)
        diff = SessionDiff.diff_sessions(s1, s2)
        if args.json:
            import json
            print(json.dumps(diff, indent=2))
        else:
            print(f"Session {diff['session1_id']} vs {diff['session2_id']}:")
            print(f"  Turn delta: {diff['turn_delta']:+d}")
            print(f"  Files added: {', '.join(diff['file_diff']['added']) or 'none'}")
            print(f"  Files removed: {', '.join(diff['file_diff']['removed']) or 'none'}")
            print(f"  Files in common: {', '.join(diff['file_diff']['common']) or 'none'}")
        sys.exit(0)

    print(f"recall-agent: {args.command} called")
    sys.exit(0)


if __name__ == "__main__":
    main()
