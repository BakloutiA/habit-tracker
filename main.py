"""Command line interface of the habit tracker.

Run with:  python main.py            (uses main.db)
           python main.py --db x.db  (uses another database file)
"""

import argparse
from datetime import date

import questionary

import analytics
import db as database
from fixtures import load_fixtures
from habit import Habit

BACK = "Back"


def choose_habit(habits, message):
    """Let the user pick a habit from a list; return it, or None for Back."""
    if not habits:
        print("There are no habits yet.")
        return None
    name = questionary.select(message, choices=[h.name for h in habits] + [BACK]).ask()
    return next((h for h in habits if h.name == name), None)


def create_habit(db):
    """Ask for name, description and periodicity, then save the new habit."""
    name = questionary.text("Name of the habit:", validate=lambda t: bool(t.strip()) or "Please enter a name").ask()
    if name is None:
        return
    description = questionary.text("Short description:").ask() or ""
    periodicity = questionary.select("How often?", choices=["daily", "weekly"]).ask()
    try:
        Habit(name, description, periodicity).save(db)
        print(f"Created {periodicity} habit '{name.strip()}'.")
    except ValueError as error:
        print(error)


def check_off_habit(db):
    """Let the user pick a habit and store a check-off with the current date and time."""
    habit = choose_habit(database.load_habits(db), "Which habit did you complete?")
    if habit is None:
        return
    already = habit.is_completed_in_period()
    when = habit.check_off(db=db)
    print(f"Checked off '{habit.name}' at {when:%Y-%m-%d %H:%M}.")
    if already:
        print(f"(It was already done this {'day' if habit.periodicity == 'daily' else 'week'}; "
              "the streak counts each period once.)")


def delete_habit(db):
    """Let the user pick a habit and delete it after confirmation."""
    habit = choose_habit(database.load_habits(db), "Which habit should be deleted?")
    if habit and questionary.confirm(f"Delete '{habit.name}' and its whole history?", default=False).ask():
        habit.delete(db)
        print(f"Deleted '{habit.name}'.")


def print_list(title, names):
    """Print a title and a bulleted list of names."""
    print(f"\n{title}")
    print("\n".join(f"  - {n}" for n in names) if names else "  (none)")


def analyse(db):
    """Show the analytics submenu until the user goes back."""
    options = [
        "All tracked habits",
        "Habits by periodicity",
        "Longest streak of all habits",
        "Longest streak of one habit",
        "Current streaks",
        "Struggled most (last 4 weeks)",
        BACK,
    ]
    while True:
        habits = database.load_habits(db)
        choice = questionary.select("What do you want to know?", choices=options).ask()
        if choice in (None, BACK):
            return
        if choice == options[0]:
            print_list("All tracked habits:", analytics.get_all_habits(habits))
        elif choice == options[1]:
            periodicity = questionary.select("Which periodicity?", choices=["daily", "weekly"]).ask()
            print_list(f"{periodicity.capitalize()} habits:", analytics.get_by_periodicity(habits, periodicity))
        elif choice == options[2]:
            name, length = analytics.longest_streak_all(habits)
            if name:
                unit = "days" if next(h for h in habits if h.name == name).periodicity == "daily" else "weeks"
                print(f"\nLongest streak: '{name}' with {length} {unit} in a row.")
            else:
                print("\nNo habits yet.")
        elif choice == options[3]:
            habit = choose_habit(habits, "Which habit?")
            if habit:
                unit = "days" if habit.periodicity == "daily" else "weeks"
                print(f"\nLongest streak of '{habit.name}': {analytics.longest_streak(habit)} {unit}.")
        elif choice == options[4]:
            print_list("Current streaks:", [f"{h.name}: {analytics.current_streak(h)} ({h.periodicity})" for h in habits])
        elif choice == options[5]:
            ranking = analytics.struggled_most(habits, date.today())
            print_list("Missed periods in the last 4 weeks:", [f"{n}: {m} missed" for n, m in ranking])
        print()


def main():
    """Open the database, load example habits on first start and run the main menu."""
    parser = argparse.ArgumentParser(description="Habit tracker")
    parser.add_argument("--db", default=database.DEFAULT_DB, help="database file (default: main.db)")
    args = parser.parse_args()

    db = database.get_db(args.db)
    if not database.load_habits(db):
        load_fixtures(db)
        print("First start: loaded 5 predefined habits with 4 weeks of example data.")

    actions = {
        "Create a habit": create_habit,
        "Check off a habit": check_off_habit,
        "Delete a habit": delete_habit,
        "Analyse my habits": analyse,
    }
    while True:
        choice = questionary.select("Habit tracker - what do you want to do?", choices=list(actions) + ["Exit"]).ask()
        if choice in (None, "Exit"):
            break
        actions[choice](db)
    db.close()
    print("Goodbye!")


if __name__ == "__main__":
    main()
