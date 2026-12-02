"""Five predefined habits with four weeks of example tracking data.

The data covers Monday 5 October 2026 to Sunday 1 November 2026 (28 days,
4 full weeks). It is loaded on the first start of the app and is used as the
test fixture, so the expected results below are fixed:

| Habit               | Periodicity | Missed                 | Longest streak |
|---------------------|-------------|------------------------|----------------|
| Brush teeth         | daily       | day 10, day 20         | 9 days         |
| Read 20 minutes     | daily       | days 5, 6, 15          | 13 days        |
| Drink 2 l of water  | daily       | none                   | 28 days        |
| Clean the flat      | weekly      | week 3                 | 2 weeks        |
| Call family         | weekly      | none (2x in week 3)    | 4 weeks        |
"""

from datetime import date, datetime, time, timedelta
from typing import List

from habit import Habit

START = date(2026, 10, 5)   # a Monday
DAYS = 28                   # four full weeks
CREATED_AT = datetime.combine(START, time(7, 30))


def _day(n: int, hour: int, minute: int = 0) -> datetime:
    """Return the datetime of day `n` (1 = 5 Oct 2026) at hour:minute."""
    return datetime.combine(START + timedelta(days=n - 1), time(hour, minute))


def _daily(missed: set, hour: int) -> List[datetime]:
    """Build one check-off per day for all 28 days except the `missed` days."""
    return [_day(n, hour, (n * 7) % 60) for n in range(1, DAYS + 1) if n not in missed]


def predefined_habits() -> List[Habit]:
    """Return the five predefined habits with their four weeks of tracking data."""
    return [
        Habit("Brush teeth", "Brush teeth for two minutes in the evening", "daily",
              CREATED_AT, _daily({10, 20}, 22)),
        Habit("Read 20 minutes", "Read a book for at least 20 minutes", "daily",
              CREATED_AT, _daily({5, 6, 15}, 21)),
        Habit("Drink 2 l of water", "Drink at least two litres of water", "daily",
              CREATED_AT, _daily(set(), 18)),
        Habit("Clean the flat", "Vacuum and tidy the whole flat", "weekly",
              CREATED_AT, [_day(6, 10), _day(13, 11), _day(27, 9, 30)]),
        Habit("Call family", "Call parents or siblings", "weekly",
              CREATED_AT, [_day(7, 19), _day(11, 20), _day(16, 18), _day(18, 19, 45), _day(25, 17)]),
    ]


def load_fixtures(db) -> List[Habit]:
    """Save the predefined habits into the database and return them."""
    return [habit.save(db) for habit in predefined_habits()]
