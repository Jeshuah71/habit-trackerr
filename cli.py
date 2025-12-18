import argparse
from habit_tracker.db import connect, init_db
from habit_tracker.logic import (
    add_habit, list_habits, mark_done, completions, stats, export_csv, export_json
)

def main():
    p = argparse.ArgumentParser(prog="habit", description="Simple CLI habit tracker")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("init", help="Initialize database")

    a = sub.add_parser("add", help="Add a habit")
    a.add_argument("name")

    l = sub.add_parser("list", help="List habits")

    d = sub.add_parser("done", help="Mark habit done")
    d.add_argument("name")
    d.add_argument("--date", help="YYYY-MM-DD (default: today)")

    s = sub.add_parser("stats", help="Show streak stats")
    s.add_argument("name")

    c = sub.add_parser("log", help="Show recent completions")
    c.add_argument("name")
    c.add_argument("--limit", type=int, default=20)

    e = sub.add_parser("export", help="Export all completions")
    e.add_argument("--csv", dest="csv_path")
    e.add_argument("--json", dest="json_path")

    args = p.parse_args()
    conn = connect()
    init_db(conn)

    if args.cmd == "init":
        print("✅ Database ready.")
    elif args.cmd == "add":
        add_habit(conn, args.name)
        print(f"✅ Added habit: {args.name}")
    elif args.cmd == "list":
        for h in list_habits(conn):
            print("-", h)
    elif args.cmd == "done":
        mark_done(conn, args.name, args.date)
        print(f"✅ Marked done: {args.name} ({args.date or 'today'})")
    elif args.cmd == "stats":
        st = stats(conn, args.name)
        print(f"Habit: {st.name}")
        print(f"Current streak: {st.current_streak}")
        print(f"Best streak:    {st.best_streak}")
        print(f"Total done:     {st.total_completions}")
    elif args.cmd == "log":
        for d in completions(conn, args.name, args.limit):
            print(d)
    elif args.cmd == "export":
        if args.csv_path:
            export_csv(conn, args.csv_path)
            print(f"✅ Wrote {args.csv_path}")
        if args.json_path:
            export_json(conn, args.json_path)
            print(f"✅ Wrote {args.json_path}")
        if not args.csv_path and not args.json_path:
            print("Provide --csv path and/or --json path")

if __name__ == "__main__":
    main()
