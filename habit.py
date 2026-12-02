"""The Habit class: the object-oriented core of the habit tracker."""

from datetime import date, datetime
from typing import List, Optional

PERIODICITIES = ("daily", "weekly")


def period_index(day: date, periodicity: str) -> int:
    """Map a date to a whole-number period index.

    Consecutive periods have consecutive indexes, which makes streaks easy
    to count: two periods are "in a row" when their indexes differ by 1.

    * daily  -> the date's ordinal (one number per calendar day)
    * weekly -> the number of the Monday-based week (one number per week)

    Args:
        day: The date to convert.
        periodicity: Either "daily" or "weekly".

    Returns:
        The period index as an int.
    """
    if periodicity == "daily":
        return day.toordinal()
    if periodicity == "weekly":
        # date(1, 1, 1) is a Monday, so (ordinal - 1) // 7 changes every Monday.
        return (day.toordinal() - 1) // 7
    raise ValueError(f"Unknown periodicity: {periodicity!r}")


class Habit:
    """A clearly defined task that must be completed once per period.

    Attributes:
        name: Unique, short name of the habit (e.g. "Brush teeth").
        description: What exactly the task is.
        periodicity: "daily" or "weekly".
        created_at: When the habit was created.
        completions: Date and time of every check-off.
        id: Database id, or None while the habit is not saved yet.
    """

    def __init__(
        self,
        name: str,
        description: str,
        periodicity: str,
        created_at: Optional[datetime] = None,
        completions: Optional[List[datetime]] = None,
        id: Optional[int] = None,
    ):
        """Create a habit; raise ValueError for an empty name or bad periodicity."""
        if not name or not name.strip():
            raise ValueError("A habit needs a name.")
        if periodicity not in PERIODICITIES:
            raise ValueError(f"Periodicity must be one of {PERIODICITIES}.")
        self.name = name.strip()
        self.description = description
        self.periodicity = periodicity
        self.created_at = created_at or datetime.now()
        self.completions = sorted(completions or [])
        self.id = id

    def check_off(self, when: Optional[datetime] = None, db=None) -> datetime:
        """Mark the task as completed.

        Args:
            when: Time of completion. Defaults to now; a past time can be
                given to record example or forgotten check-offs.
            db: Optional sqlite3 connection. If given, the check-off is saved.

        Returns:
            The timestamp that was recorded.
        """
        when = when or datetime.now()
        self.completions.append(when)
        self.completions.sort()
        if db is not None:
            from db import add_completion

            add_completion(db, self.id, when)
        return when

    def is_completed_in_period(self, day: Optional[date] = None) -> bool:
        """Return True if the task was already checked off in the period of `day`."""
        day = day or date.today()
        return period_index(day, self.periodicity) in self.period_keys()

    def period_keys(self) -> List[int]:
        """Return the sorted, unique period indexes in which the task was completed."""
        return sorted({period_index(c.date(), self.periodicity) for c in self.completions})

    def save(self, db) -> "Habit":
        """Store a new habit in the database and remember its id."""
        from db import add_habit

        self.id = add_habit(db, self)
        return self

    def delete(self, db) -> None:
        """Delete this habit and all its completions from the database."""
        from db import delete_habit

        delete_habit(db, self.id)

    def __repr__(self) -> str:
        return (
            f"Habit(name={self.name!r}, periodicity={self.periodicity!r}, "
            f"completions={len(self.completions)})"
        )
