from __future__ import annotations
from dataclasses import dataclass
from datetime import date, datetime, timedelta
import json
import csv

ISO = "%Y-%m-%d"

@dataclass(frozen=True)
class HabitStats:
    name: str
    current_streak: int
    best_streak: int
    total_completions: int

def _parse(d: str) -> date:
    return datetime.strptime(d, ISO).date()

def add_habit(conn, name: str, created_at: str | None = None) -> None:
    created_at = created_at or date.today().strftime(ISO)
    conn.execute("INSERT INTO habits(name, created_at) VALUES(?, ?)", (name, created_at))
    conn.commit()

def list_habits(conn) -> list[str]:
    rows = conn.execute("SELECT name FROM habits ORDER BY name").fetchall()
    return [r["name"] for r in rows]

def _habit_id(conn, name: str) -> int:
    row = conn.execute("SELECT id FROM habits WHERE name = ?", (name,)).fetchone()
    if not row:
        raise ValueError(f"Habit '{name}' not found. Add it first.")
    return int(row["id"])

def mark_done(conn, name: str, d: str | None = None) -> None:
    d = d or date.today().strftime(ISO)
    hid = _habit_id(conn, name)
    conn.execute("INSERT OR IGNORE INTO completions(habit_id, date) VALUES(?, ?)", (hid, d))
    conn.commit()

def completions(conn, name: str, limit: int = 30) -> list[str]:
    hid = _habit_id(conn, name)
    rows = conn.execute(
        "SELECT date FROM completions WHERE habit_id=? ORDER BY date DESC LIMIT ?",
        (hid, limit),
    ).fetchall()
    return [r["date"] for r in rows]

def streaks_from_dates(iso_dates: list[str]) -> tuple[int, int]:
    """Return (current_streak, best_streak) from a list of ISO dates (any order)."""
    if not iso_dates:
        return 0, 0

    days = sorted({_parse(d) for d in iso_dates})
    best = cur = 1
    for i in range(1, len(days)):
        if days[i] == days[i - 1] + timedelta(days=1):
            cur += 1
        else:
            best = max(best, cur)
            cur = 1
    best = max(best, cur)

    today = date.today()
    day_set = set(days)

    # current streak counts backwards from today if today or yesterday is completed
    if today not in day_set and (today - timedelta(days=1)) not in day_set:
        current = 0
    else:
        current = 0
        d = today if today in day_set else today - timedelta(days=1)
        while d in day_set:
            current += 1
            d -= timedelta(days=1)

    return current, best

def stats(conn, name: str) -> HabitStats:
    iso = completions(conn, name, limit=10_000)
    current, best = streaks_from_dates(iso)
    return HabitStats(name=name, current_streak=current, best_streak=best, total_completions=len(set(iso)))

def export_csv(conn, out_path: str) -> None:
    rows = conn.execute("""
        SELECT h.name AS habit, c.date AS date
        FROM completions c
        JOIN habits h ON h.id = c.habit_id
        ORDER BY h.name, c.date
    """).fetchall()

    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["habit", "date"])
        for r in rows:
            w.writerow([r["habit"], r["date"]])

def export_json(conn, out_path: str) -> None:
    rows = conn.execute("""
        SELECT h.name AS habit, c.date AS date
        FROM completions c
        JOIN habits h ON h.id = c.habit_id
        ORDER BY h.name, c.date
    """).fetchall()

    data = [{"habit": r["habit"], "date": r["date"]} for r in rows]
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
