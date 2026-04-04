#!/usr/bin/env python3
"""Entry point for the CLI Task Manager."""

import sys
from cli_parser import build_parser
from logic_engine import add_task, list_tasks, update_task, delete_task, get_task
from datetime_helper import to_local

PRIORITY_COLOR = {"High": "\033[91m", "Medium": "\033[93m", "Low": "\033[92m"}
RESET = "\033[0m"


def _fmt_task(task: dict, detailed: bool = False) -> str:
    color = PRIORITY_COLOR.get(task.get("priority", "Medium"), "")
    due_raw = task.get("due_date")
    tz = task.get("timezone", "UTC")
    due_display = to_local(due_raw, tz) if due_raw else "—"

    short_id = task["id"][:8]
    line = (
        f"{color}[{task['priority']:6}]{RESET} "
        f"#{short_id}  "
        f"{task['status']:11}  "
        f"due: {due_display:<26}  "
        f"{task['description']}"
    )
    if detailed:
        line += (
            f"\n  Full ID  : {task['id']}"
            f"\n  Created  : {task.get('created_at', '—')}"
            f"\n  Timezone : {tz}"
        )
    return line


def cmd_add(args):
    task = add_task(
        description=args.description,
        due_date=getattr(args, "due", None),
        timezone=args.tz,
        priority=args.priority,
    )
    print(f"Task added: #{task['id'][:8]} — {task['description']}")


def cmd_list(args):
    tasks = list_tasks(sort=not args.no_sort, filter_status=args.status)
    if not tasks:
        print("No tasks found.")
        return
    header = f"{'Priority':8}  {'ID':8}  {'Status':11}  {'Due':26}  Description"
    print(header)
    print("-" * len(header))
    for task in tasks:
        print(_fmt_task(task))


def cmd_update(args):
    fields = {}
    if args.description:
        fields["description"] = args.description
    if args.due:
        fields["due_date"] = args.due
    if args.tz:
        fields["timezone"] = args.tz
    if args.priority:
        fields["priority"] = args.priority
    if args.status:
        fields["status"] = args.status
    if not fields:
        print("Nothing to update — provide at least one field flag.")
        sys.exit(1)
    task = update_task(args.id, **fields)
    print(f"Task updated: #{task['id'][:8]}")


def cmd_delete(args):
    task = delete_task(args.id)
    print(f"Task deleted: #{task['id'][:8]} — {task['description']}")


def cmd_show(args):
    task = get_task(args.id)
    print(_fmt_task(task, detailed=True))


COMMANDS = {
    "add": cmd_add,
    "list": cmd_list,
    "update": cmd_update,
    "delete": cmd_delete,
    "show": cmd_show,
}


def main():
    parser = build_parser()
    args = parser.parse_args()
    try:
        COMMANDS[args.command](args)
    except (ValueError, LookupError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
