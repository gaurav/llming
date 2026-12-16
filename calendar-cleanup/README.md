# calendar-cleanup

Prints every task on a calendar that doubles as a task list, oldest first, so the ones that were
never done or rescheduled stand out.

The calendar in question is called "Tasks": small things get dropped onto it at a time that means
something, either a good moment to do the work or the deadline it has to beat, so they show up
alongside meetings without a separate tool to open. Once or twice a week I scan back a week or two,
delete what's done and drag anything still live into the current week. Tasks missed on that pass
just sit there, out of sight. This script lists them all, each with how many days ago (or ahead) it
falls.

Recurring tasks are listed at the occurrence that matters now (the next one due, or the last one if
the series has ended), not at the date the series began. Otherwise a weekly habit started in 2023
would sit at the top as "1250 days ago" every week and bury the real stragglers. If earlier
occurrences were never deleted, the line says how many and gives the latest one's date, because
they may have been missed.

## Running it

Export the calendar from Calendar.app (select it in the sidebar, then **File ▸ Export ▸ Export…**)
and save it as `calendar-cleanup/data/Tasks.ics`. Then, from the repository root:

```bash
uv run calendar-cleanup/list_events.py | tee calendar-cleanup/data/last-run.log
```

`--input path/to/other.ics` reads a different export, and `--today YYYY-MM-DD` pretends it is
another day. The list goes to stdout and progress messages to stderr, so piping the output keeps
just the list.

Each line reads like this:

```text
 - 34 days ago: Water the fern -- Sun, Jul 5, 2026 (all day)
```

Dates and times are shown in this computer's time zone, whatever zone the task was created in. A
task spanning several days reads `In progress` while it runs, and its age counts from its last day.
Anything more than a couple of weeks old is a candidate to delete or reschedule.

To run the tests: `uv run pytest calendar-cleanup`.

## Watch out for

- **Keep the export in `data/`.** It is a real, personal task list, `data/` is gitignored, and
  this repository is public. Anything a test needs goes in `tests/fixtures/`, which holds a made-up
  calendar for that reason.
- **The export is a snapshot.** The script never talks to Calendar itself, so a list from last
  week's export says nothing about what has been cleared since. Export again before each pass.
- **A task that repeats less often than once a year can be misreported** as `(recurring, series
  ended)`. The script only looks 400 days ahead for the next occurrence; if the next one falls
  further out, it shows the last past one instead. Raise `HORIZON_DAYS` in `list_events.py` if such
  a task ever turns up.
- **A recurring task with every occurrence deleted** (each one removed by an `EXDATE`) has nothing
  to report. It is left out of the list, with a warning on stderr.

## Possible next steps

- Read the calendar directly from macOS (through EventKit, or a tool such as `icalBuddy`) so there
  is no export to forget to refresh.
- An option to print only overdue tasks, or only those older than some number of days, since those
  are the ones the weekly pass is looking for.

`CLAUDE.md` in this directory covers how the date for each task is chosen, why a library does the
recurrence expansion, and what the test fixture covers.
