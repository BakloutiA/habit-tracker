"""Unit tests for the habit tracker. Run with:  pytest"""

from datetime import date, datetime

import pytest

import analytics
import db as database
from fixtures import load_fixtures, predefined_habits
from habit import Habit, period_index


@pytest.fixture
def db():
    """A fresh in-memory database filled with the 5 predefined habits."""
    connection = database.get_db(":memory:")
    load_fixtures(connection)
    yield connection
    connection.close()


@pytest.fixture
def habits(db):
    """The predefined habits as loaded back from the database."""
    return database.load_habits(db)


def by_name(habits, name):
    return next(h for h in habits if h.name == name)


# --- Habit class -------------------------------------------------------------

def test_habit_rejects_bad_input():
    with pytest.raises(ValueError):
        Habit("", "no name", "daily")
    with pytest.raises(ValueError):
        Habit("Yoga", "wrong periodicity", "monthly")


def test_check_off_records_timestamp():
    habit = Habit("Yoga", "10 minutes", "daily")
    when = habit.check_off(datetime(2026, 11, 2, 7, 0))
    assert habit.completions == [when]
    assert habit.is_completed_in_period(date(2026, 11, 2))
    assert not habit.is_completed_in_period(date(2026, 11, 3))


def test_period_index_weekly_changes_on_monday():
    sunday, monday = date(2026, 11, 1), date(2026, 11, 2)
    assert period_index(monday, "weekly") == period_index(sunday, "weekly") + 1
    assert period_index(sunday, "weekly") == period_index(date(2026, 10, 26), "weekly")


def test_several_check_offs_in_one_period_count_once():
    habit = Habit("Run", "", "daily", completions=[datetime(2026, 11, 2, 7), datetime(2026, 11, 2, 19)])
    assert habit.period_keys() == [date(2026, 11, 2).toordinal()]


# --- Database ----------------------------------------------------------------

def test_fixtures_are_stored_with_four_weeks_of_data(habits):
    assert len(habits) == 5
    assert all(h.created_at == datetime(2026, 10, 5, 7, 30) for h in habits)
    assert len(by_name(habits, "Drink 2 l of water").completions) == 28


def test_create_check_off_and_reload(db):
    habit = Habit("Meditate", "5 minutes", "daily").save(db)
    habit.check_off(datetime(2026, 11, 3, 8, 15), db=db)
    reloaded = database.find_habit(db, "Meditate")
    assert reloaded.periodicity == "daily"
    assert reloaded.completions == [datetime(2026, 11, 3, 8, 15)]


def test_duplicate_names_are_rejected(db):
    with pytest.raises(ValueError):
        Habit("Brush teeth", "again", "daily").save(db)


def test_delete_removes_habit_and_completions(db):
    database.find_habit(db, "Call family").delete(db)
    assert database.find_habit(db, "Call family") is None
    assert db.execute("SELECT COUNT(*) FROM completions WHERE habit_id NOT IN (SELECT id FROM habits)").fetchone()[0] == 0


# --- Analytics ---------------------------------------------------------------

def test_get_all_habits(habits):
    assert sorted(analytics.get_all_habits(habits)) == sorted(h.name for h in predefined_habits())


def test_get_by_periodicity(habits):
    assert sorted(analytics.get_by_periodicity(habits, "daily")) == ["Brush teeth", "Drink 2 l of water", "Read 20 minutes"]
    assert sorted(analytics.get_by_periodicity(habits, "weekly")) == ["Call family", "Clean the flat"]


@pytest.mark.parametrize("name, expected", [
    ("Brush teeth", 9),
    ("Read 20 minutes", 13),
    ("Drink 2 l of water", 28),
    ("Clean the flat", 2),
    ("Call family", 4),
])
def test_longest_streak_per_habit(habits, name, expected):
    assert analytics.longest_streak(by_name(habits, name)) == expected


def test_longest_streak_of_all_habits(habits):
    assert analytics.longest_streak_all(habits) == ("Drink 2 l of water", 28)
    assert analytics.longest_streak_all([]) == (None, 0)


def test_current_streak(habits):
    monday_after = date(2026, 11, 2)  # day after the fixture period
    assert analytics.current_streak(by_name(habits, "Brush teeth"), monday_after) == 8
    assert analytics.current_streak(by_name(habits, "Call family"), monday_after) == 4
    assert analytics.current_streak(by_name(habits, "Brush teeth"), date(2026, 11, 10)) == 0


def test_struggled_most(habits):
    ranking = analytics.struggled_most(habits, today=date(2026, 11, 2), days=28)
    assert ranking[0] == ("Read 20 minutes", 3)
    assert dict(ranking) == {
        "Read 20 minutes": 3, "Brush teeth": 2, "Clean the flat": 1,
        "Call family": 0, "Drink 2 l of water": 0,
    }


def test_analytics_do_not_change_habits(habits):
    before = [list(h.completions) for h in habits]
    analytics.longest_streak_all(habits)
    analytics.struggled_most(habits, date(2026, 11, 2))
    assert [h.completions for h in habits] == before
