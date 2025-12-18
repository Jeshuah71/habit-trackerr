from habit_tracker.logic import streaks_from_dates

def test_streaks_basic():
    current, best = streaks_from_dates(["2025-01-01", "2025-01-02", "2025-01-04"])
    assert best == 2
    assert current in (0, 1, 2, 3)  # depends on today; just ensure no crash
