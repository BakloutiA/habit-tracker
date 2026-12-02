# Habit Tracker

A command line habit tracker written in Python, built for the IU course
*Object Oriented and Functional Programming with Python* (DLBDSOOFPP01).

- Habits are objects of the `Habit` class (object-oriented programming).
- All analysis lives in `analytics.py` as pure functions (functional programming).
- Data is stored between sessions in a SQLite database (`main.db`).
- Five predefined habits with four weeks of example data are included.

## Requirements

- Python 3.7 or later
- `pip`

## Installation

```bash
git clone <your-repository-url>
cd habit-tracker
pip install -r requirements.txt
```

## Running the app

```bash
python main.py
```

On the first start the database is empty, so the five predefined habits
are loaded automatically. Use the arrow keys and Enter to navigate the menus.
To use a different database file: `python main.py --db my_habits.db`.

### Create a habit
Main menu → **Create a habit** → enter a name and a short description →
choose **daily** or **weekly**. Habit names must be unique.

### Complete (check off) a habit
Main menu → **Check off a habit** → pick the habit. The current date and time
are saved. A daily habit must be checked off at least once per calendar day,
a weekly habit at least once per week (Monday to Sunday); missing a period
breaks the streak. Checking off twice in one period is allowed but counts once.

### Delete a habit
Main menu → **Delete a habit** → pick the habit → confirm. Its whole history
is deleted too.

### Analyse your habits
Main menu → **Analyse my habits**:

| Option | Answers |
| --- | --- |
| All tracked habits | Which habits do I track? |
| Habits by periodicity | What are my daily (or weekly) habits? |
| Longest streak of all habits | Which habit has my best streak ever? |
| Longest streak of one habit | What is my best streak for habit X? |
| Current streaks | Which streaks are still running? |
| Struggled most (last 4 weeks) | Which habits did I break most often? |

## Predefined habits (test fixture)

Example data covers 5 Oct 2026 – 1 Nov 2026 (four full weeks).

| Habit | Periodicity | Longest streak |
| --- | --- | --- |
| Brush teeth | daily | 9 days |
| Read 20 minutes | daily | 13 days |
| Drink 2 l of water | daily | 28 days |
| Clean the flat | weekly | 2 weeks |
| Call family | weekly | 4 weeks |

## Running the tests

```bash
pytest
```

The tests use a temporary in-memory database, so your own data in `main.db`
is never touched.

## Project structure

| File | Purpose |
| --- | --- |
| `habit.py` | `Habit` class and the period logic |
| `db.py` | SQLite storage: create tables, save, load, delete |
| `analytics.py` | Functional analytics (pure functions) |
| `fixtures.py` | 5 predefined habits with 4 weeks of data |
| `main.py` | Command line interface (questionary menus) |
| `test_project.py` | pytest unit tests |
