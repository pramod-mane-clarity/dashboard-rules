"""CLI argument parsing using argparse."""

import argparse


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="task",
        description="CLI Task Manager — terminal-based task management with timezone support.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # --- add ---
    add_p = subparsers.add_parser("add", help="Add a new task")
    add_p.add_argument("description", help="Task description")
    add_p.add_argument("--due", metavar="DUE_DATE",
                       help="Due date in ISO 8601 UTC format, e.g. 2026-04-10T18:30:00Z")
    add_p.add_argument("--tz", default="UTC", metavar="TIMEZONE",
                       help="Timezone for display, e.g. Asia/Kolkata or UTC+5:30 (default: UTC)")
    add_p.add_argument("--priority", choices=["Low", "Medium", "High"],
                       default="Medium", help="Task priority (default: Medium)")

    # --- list ---
    list_p = subparsers.add_parser("list", help="List tasks")
    list_p.add_argument("--status", choices=["pending", "in_progress", "done"],
                        help="Filter by status")
    list_p.add_argument("--no-sort", action="store_true",
                        help="Disable sorting by due date")

    # --- update ---
    upd_p = subparsers.add_parser("update", help="Update a task")
    upd_p.add_argument("id", help="Task ID")
    upd_p.add_argument("--description", help="New description")
    upd_p.add_argument("--due", metavar="DUE_DATE", help="New due date (ISO 8601 UTC)")
    upd_p.add_argument("--tz", metavar="TIMEZONE", help="New display timezone")
    upd_p.add_argument("--priority", choices=["Low", "Medium", "High"], help="New priority")
    upd_p.add_argument("--status", choices=["pending", "in_progress", "done"], help="New status")

    # --- delete ---
    del_p = subparsers.add_parser("delete", help="Delete a task")
    del_p.add_argument("id", help="Task ID")

    # --- show ---
    show_p = subparsers.add_parser("show", help="Show details of a single task")
    show_p.add_argument("id", help="Task ID")

    return parser
