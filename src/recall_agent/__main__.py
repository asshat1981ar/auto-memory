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

    print(f"recall-agent: {args.command} called")
    sys.exit(0)


if __name__ == "__main__":
    main()
