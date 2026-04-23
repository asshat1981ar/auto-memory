"""recall-agent CLI -- autonomous memory-first agent."""
import argparse
import sys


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
    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(0)
    print(f"recall-agent: {args.command} called")
    sys.exit(0)


if __name__ == "__main__":
    main()
