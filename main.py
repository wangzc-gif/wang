"""CLI entry point for the PDF research assistant."""

import argparse
import asyncio
import sys

from orchestrator import run_agent


def main() -> None:
    parser = argparse.ArgumentParser(
        description="PDF Research Assistant — DeepSeek + MCP tools"
    )
    parser.add_argument(
        "query",
        nargs="?",
        help='Question about your PDFs, e.g. "List all PDFs and summarize report.pdf"',
    )
    parser.add_argument(
        "-i",
        "--interactive",
        action="store_true",
        help="Interactive chat mode",
    )
    args = parser.parse_args()

    if args.interactive:
        print("PDF Research Assistant (type 'exit' to quit)\n")
        while True:
            try:
                query = input("You: ").strip()
            except (EOFError, KeyboardInterrupt):
                print()
                break
            if not query or query.lower() in {"exit", "quit", "q"}:
                break
            try:
                answer = asyncio.run(run_agent(query))
                print(f"\nAssistant:\n{answer}\n")
            except Exception as exc:
                print(f"Error: {exc}", file=sys.stderr)
        return

    if not args.query:
        parser.print_help()
        sys.exit(1)

    try:
        answer = asyncio.run(run_agent(args.query))
        print(answer)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
