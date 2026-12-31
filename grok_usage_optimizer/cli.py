"""Command-line entry point."""

from __future__ import annotations

import argparse
import json
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from grok_usage_optimizer.cron import CronError, estimate_runs_per_week, parse_cron
from grok_usage_optimizer.guides import find_more_usage, grok_build_tips
from grok_usage_optimizer.routines import Routine, format_advice, optimize_routines
from grok_usage_optimizer.usage import format_usage_report, parse_usage_report

ROOT = Path(__file__).resolve().parent.parent
WEB_DIR = ROOT / "web"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="grok-usage-optimizer",
        description=(
            "Track weekly Grok usage, estimate routine runs, and find official ways "
            "to stretch or add usage. Facts can change: always check grok.com and docs.grok.com."
        ),
    )
    sub = parser.add_subparsers(dest="command")

    usage = sub.add_parser("usage", help="Paste a weekly usage report and rank top consumers")
    usage.add_argument("--file", "-f", help="Read the report from a file instead of stdin")

    cron = sub.add_parser("cron", help="Estimate how many times a cron schedule runs per week")
    cron.add_argument("expression", help='Five-part cron, for example "0 8 * * 1-5"')

    optimize = sub.add_parser("optimize", help="Suggest cheaper routine schedules from JSON")
    optimize.add_argument("--file", "-f", help="Read routines JSON from a file instead of stdin")

    sub.add_parser("find-more", help="Show official ways to find more usage")
    sub.add_parser("tips", help="Show Grok Build cloud-agent tips")

    web = sub.add_parser("web", help="Open the static web page on a local server")
    web.add_argument("--port", type=int, default=8000)
    web.add_argument("--bind", default="127.0.0.1")

    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return 0

    try:
        if args.command == "usage":
            return _cmd_usage(args.file)
        if args.command == "cron":
            return _cmd_cron(args.expression)
        if args.command == "optimize":
            return _cmd_optimize(args.file)
        if args.command == "find-more":
            sys.stdout.write(find_more_usage())
            return 0
        if args.command == "tips":
            sys.stdout.write(grok_build_tips())
            return 0
        if args.command == "web":
            return _cmd_web(args.bind, args.port)
    except CronError as exc:
        print(f"Schedule error: {exc}", file=sys.stderr)
        return 2
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"Could not run that command: {exc}", file=sys.stderr)
        return 2
    return 0


def _read_text(path: str | None) -> str:
    if path:
        return Path(path).read_text(encoding="utf-8")
    if sys.stdin.isatty():
        print("Paste the text, then press Ctrl-D.", file=sys.stderr)
    return sys.stdin.read()


def _cmd_usage(path: str | None) -> int:
    report = parse_usage_report(_read_text(path))
    print(format_usage_report(report))
    return 0


def _cmd_cron(expression: str) -> int:
    parse_cron(expression)
    runs = estimate_runs_per_week(expression)
    print(f"{expression}")
    print(f"About {runs} runs a week")
    return 0


def _cmd_optimize(path: str | None) -> int:
    payload = json.loads(_read_text(path) or "{}")
    raw_routines = payload.get("routines", payload if isinstance(payload, list) else [])
    routines = [
        Routine(
            name=item.get("name", "Untitled routine"),
            cron=item["cron"],
            kind=item.get("kind", "schedule"),
            runs_per_week=item.get("runs_per_week"),
        )
        for item in raw_routines
    ]
    print(format_advice(optimize_routines(routines)), end="")
    return 0


def _cmd_web(bind: str, port: int) -> int:
    if not WEB_DIR.exists():
        raise FileNotFoundError(f"Web folder missing: {WEB_DIR}")

    class Handler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(WEB_DIR), **kwargs)

    server = ThreadingHTTPServer((bind, port), Handler)
    print(f"Open http://{bind}:{port}/ in your browser. Press Ctrl-C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    return 0
