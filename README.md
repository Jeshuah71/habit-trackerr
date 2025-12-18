# Habit Tracker (CLI)

A tiny habit tracker with SQLite, streaks, and export.

## Install (editable)
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e .

## Usage
habit init
habit add read
habit done read
habit stats read
habit log read --limit 10
habit export --csv habits.csv --json habits.json
