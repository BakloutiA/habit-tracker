"""Analytics module, written in the functional programming style.

Every function here is pure: it only reads the habits it is given, never
changes them, never touches the database and returns a new value. This
makes the results predictable and easy to test.
"""

from datetime import date, timedelta
from functools import reduce
from typing import List, Optional, Tuple

from habit import Habit, period_index


def get_all_habits(habits: List[Habit]) -> List[str]:
    """Return the names of all currently tracked habits."""
    return list(map(lambda h: h.name, habits))


def get_by_periodicity(habits: List[Habit], periodicity: str) -> List[str]:
    """Return the names of all habits with the given periodicity ("daily" or "weekly")."""
    return list(map(lambda h: h.name, filter(lambda h: h.periodicity == periodicity, habits)))


def _streak_step(acc: Tuple[int, int, Optional[int]], key: int) -> Tuple[int, int, Optional[int]]:
    """Reducer for streaks: acc = (current run, best run, previous period index)."""
    current, best, previous = acc
    follows = previous is not None and key == previous + 1
    current = current + 1 if follows else 1
    return current, max(best, current), key


def longest_streak(habit: Habit) -> int:
    """Return the longest run of consecutive completed periods for one habit."""
    return reduce(_streak_step, habit.period_keys(), (0, 0, None))[1]


def longest_streak_all(habits: List[Habit]) -> Tuple[Optional[str], int]:
    """Return (name, length) of the habit with the longest streak of all habits.

    Returns (None, 0) if there are no habits.
    """
    return max(
        map(lambda h: (h.name, longest_streak(h)), habits),
        key=lambda pair: pair[1],
        default=(None, 0),
    )


def current_streak(habit: Habit, today: Optional[date] = None) -> int:
    """Return the streak that is still running today.

    The current period still counts as "not broken" while it is in progress,
    so a run that ended in the previous period is still current.
    """
    today = today or date.today()
    now = period_index(today, habit.periodicity)
    keys = [k for k in habit.period_keys() if k <= now]
    if not keys or keys[-1] < now - 1:
        return 0
    return reduce(_streak_step, keys, (0, 0, None))[0]


def missed_periods(habit: Habit, start: date, end: date) -> int:
    """Count the periods between `start` and `end` (inclusive) without any check-off.

    Periods before the habit was created are not counted.
    """
    first = max(period_index(start, habit.periodicity),
                period_index(habit.created_at.date(), habit.periodicity))
    last = period_index(end, habit.periodicity)
    done = set(habit.period_keys())
    return len(list(filter(lambda k: k not in done, range(first, last + 1))))


def _end_of_last_period(habit: Habit, today: date) -> date:
    """Return the last day of the period before the current one."""
    if habit.periodicity == "daily":
        return today - timedelta(days=1)
    return today - timedelta(days=today.weekday() + 1)  # the Sunday before this week


def struggled_most(habits: List[Habit], today: Optional[date] = None, days: int = 28) -> List[Tuple[str, int]]:
    """Rank habits by how often they were broken in the last `days` days.

    The current, unfinished period is left out. Returns (name, missed periods)
    pairs, most missed first.
    """
    today = today or date.today()
    start = today - timedelta(days=days)
    return sorted(
        map(lambda h: (h.name, missed_periods(h, start, _end_of_last_period(h, today))), habits),
        key=lambda pair: (-pair[1], pair[0]),
    )
