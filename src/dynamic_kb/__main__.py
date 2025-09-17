"""Allow running the Dynamic Knowledge Base via python -m dynamic_kb."""

from .cli import FLOW_MAP, main


if __name__ == "__main__":  # pragma: no cover - convenience entrypoint
    import argparse

    parser = argparse.ArgumentParser(description="Dynamic Knowledge Base bootstrapper")
    parser.add_argument("topic", help="Topic to research")
    parser.add_argument(
        "--goal",
        dest="goals",
        action="append",
        default=[],
        help="Optional coverage goal (can be repeated)",
    )
    parser.add_argument(
        "--flow",
        choices=sorted(FLOW_MAP.keys()),
        default="master",
        help="Which flow to run",
    )
    parser.add_argument(
        "--question",
        default="",
        help="Optional user question for the query flow",
    )
    args = parser.parse_args()

    main(args.topic, args.goals, args.flow, args.question or None)
