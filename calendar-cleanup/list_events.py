#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = [
#   "click",
#   "icalendar",
#   "recurring-ical-events",
# ]
# ///

"""
List every task on a calendar, sorted by date, so stale ones are easy to spot.

Input is an .ics export of the calendar used as a task list (default
`data/Tasks.ics`). Output is one line per task on stdout:

    Found 53 tasks:
     - 34 days ago: Water the fern -- Sun, Jul 5, 2026 (all day)
     - In 18 days: [R] Tidy the workbench -- Wed, Aug 26, 2026 from 8:00pm to 8:30pm EDT (recurring, next occurrence)

Recurring tasks are reported at the occurrence that matters now -- the next one
due, or the last one that ever happened if the series has run out -- rather than
at the original DTSTART, which for a long-running weekly task is years in the
past and would swamp the genuinely stale entries.
"""

import logging
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

import click
import recurring_ical_events
from icalendar import Calendar

# An occurrence this far ahead is far enough: the least frequent series here is
# semiannual, so every live series has an instance inside a year.
# ponytail: widen if a task ever recurs less often than annually.
HORIZON_DAYS = 400


def normalize_datetime(dt):
    """Convert a date to datetime for comparison purposes."""
    if dt is None:
        return datetime.min
    if isinstance(dt, datetime):
        # Remove timezone info for comparison; local_span has put every time in one zone
        return dt.replace(tzinfo=None) if dt.tzinfo else dt
    elif isinstance(dt, date):
        # Convert date to datetime at midnight
        return datetime.combine(dt, datetime.min.time())
    return datetime.min


def to_local(dt):
    """Move a time into this machine's zone. Dates are unchanged; a zoneless time is local."""
    return dt.astimezone() if isinstance(dt, datetime) else dt


def local_span(event):
    """An event's start and end, in local time.

    Every date comparison and every printed time goes through this. "Today" is a local date, so a
    task's day has to be one too, and the calendar mixes time zones, so times only sort correctly
    once they share one.
    """
    # .end also covers a task that has a DURATION, or neither that nor a DTEND.
    return to_local(event.get("dtstart").dt), to_local(event.end)


def as_date(dt):
    """Reduce a date-or-datetime to a plain date."""
    return dt.date() if isinstance(dt, datetime) else dt


def last_day(start, end):
    """The last date a task touches.

    An all-day task's end is the day after it finishes, and a timed one ending at midnight is over
    before that day begins, so step back from the end before taking its date.
    """
    if end is None:
        return as_date(start)
    step = timedelta(microseconds=1) if isinstance(end, datetime) else timedelta(days=1)
    return max(as_date(start), as_date(end - step))


def calculate_days_until(start, today, end=None):
    """Days from today to a task: to its start, 0 while it runs, then back to its last day."""
    if start is None:
        return None

    if today < as_date(start):
        return (as_date(start) - today).days
    return min((last_day(start, end) - today).days, 0)


def format_days_until(days_until):
    """Phrase a day offset the way it reads best in a scan."""
    if days_until is None:
        return "Unknown"
    if days_until == 0:
        return "Today"
    if days_until == 1:
        return "Tomorrow"
    if days_until == -1:
        return "Yesterday"
    if days_until < 0:
        return f"{abs(days_until)} days ago"
    return f"In {days_until} days"


def format_date(dt):
    return dt.strftime("%a, %b %-d, %Y")


def format_time(dt):
    return dt.strftime("%-I:%M%p").lower()


def format_event_datetime(start_dt, end_dt):
    """Format start and end times in short locale format."""
    if start_dt is None:
        return "Unknown date"

    date_part = format_date(start_dt)
    end_day = last_day(start_dt, end_dt)
    several_days = end_day != as_date(start_dt)

    # Check if it's a date-only event
    if not isinstance(start_dt, datetime):
        # All-day event
        if several_days:
            return f"{date_part} to {format_date(end_day)} (all day)"
        return f"{date_part} (all day)"

    # Format: "Sat, Feb 23, 2026 from 2:30pm to 3:30pm EST"
    start_time = format_time(start_dt)
    # The label follows the last time printed, and a clock change can fall between the two.
    labelled = end_dt if several_days else start_dt
    tz_abbr = labelled.strftime("%Z") if labelled.tzinfo else ""

    # Expansion gives a task with no DTEND a zero-length one; that reads as a
    # moment, not a range.
    if several_days:
        when = f"{date_part} at {start_time} to {format_date(end_dt)} at {format_time(end_dt)}"
    elif isinstance(end_dt, datetime) and end_dt != start_dt:
        when = f"{date_part} from {start_time} to {format_time(end_dt)}"
    else:
        when = f"{date_part} at {start_time}"

    return f"{when} {tz_abbr}" if tz_abbr else when


def read_masters(cal):
    """Map each UID to its original VEVENT, its summary and whether it recurs.

    Expanded occurrences don't carry RRULE, so whether a task repeats has to be
    read off the original VEVENTs. A series with a modified instance has two
    VEVENTs sharing a UID; the one without RECURRENCE-ID is the master.
    """
    masters = {}
    for event in cal.walk("VEVENT"):
        uid = str(event.get("uid"))
        if uid in masters and event.get("recurrence-id") is not None:
            continue
        masters[uid] = {
            "event": event,
            "summary": str(event.get("summary", "No title")),
            "recurring": event.get("rrule") is not None,
        }
    return masters


def pick_occurrence(occurrences, today):
    """The occurrence worth showing: the one in progress or next due, else the last one held.

    Returns it, whether it is still to finish, and the occurrences before it. Finished occurrences
    get deleted from the calendar, so any still there before a live one were probably missed.
    """
    occurrences.sort(key=lambda o: normalize_datetime(local_span(o)[0]))
    for index, occurrence in enumerate(occurrences):
        if last_day(*local_span(occurrence)) >= today:
            return occurrence, True, occurrences[:index]
    return occurrences[-1], False, occurrences[:-1]


def collect_tasks(ics_path, today):
    """Return one row per task, sorted by the date it should be judged on."""
    cal = Calendar.from_ical(Path(ics_path).read_bytes())
    masters = read_masters(cal)
    logging.info("Read %d tasks from %s", len(masters), ics_path)

    starts = [
        as_date(event.get("dtstart").dt)
        for event in cal.walk("VEVENT")
        if event.get("dtstart")
    ]
    if not starts:
        return []

    # Open the window two days early: a calendar-wide X-WR-TIMEZONE makes the library move UTC times
    # into that zone, which can put the earliest task on a date before any DTSTART in the file.
    horizon = today + timedelta(days=HORIZON_DAYS)
    occurrences = recurring_ical_events.of(cal).between(
        min(starts) - timedelta(days=2), horizon
    )
    logging.info("Expanded to %d occurrences", len(occurrences))

    by_uid = defaultdict(list)
    for occurrence in occurrences:
        by_uid[str(occurrence.get("uid"))].append(occurrence)

    rows = []
    for uid, master in masters.items():
        dtstart = master["event"].get("dtstart")
        if by_uid[uid]:
            occurrence, upcoming, past = pick_occurrence(by_uid[uid], today)
        elif dtstart and as_date(dtstart.dt) >= horizon:
            # Starts past the window, so its own start is the next one due. Stretching the window
            # to reach it would expand every endless series that far as well.
            occurrence, upcoming, past = master["event"], True, []
        else:
            logging.warning(
                "Leaving out %r: it has no occurrence left before %s", master["summary"], horizon
            )
            continue
        start, end = local_span(occurrence)
        rows.append(
            {
                # A modified instance carries its own summary; prefer it.
                "summary": str(occurrence.get("summary", master["summary"])),
                "start": start,
                "end": end,
                "recurring": master["recurring"],
                "upcoming": upcoming,
                "past_count": len(past),
                "latest_past": local_span(past[-1])[0] if past else None,
            }
        )

    # Sort by day count before start time, so a long task sits where its "In progress" or "3 days
    # ago" says it should, not back where it began.
    rows.sort(
        key=lambda row: (
            calculate_days_until(row["start"], today, row["end"]),
            normalize_datetime(row["start"]),
        )
    )
    return rows


def format_task(row, today):
    """Render one task as a single scannable line."""
    days_until = calculate_days_until(row["start"], today, row["end"])
    in_progress = days_until == 0 and as_date(row["start"]) < today
    days_str = "In progress" if in_progress else format_days_until(days_until)
    date_str = format_event_datetime(row["start"], row["end"])
    line = f" - {days_str}: {row['summary']} -- {date_str}"
    if row["recurring"]:
        if in_progress:
            state = "current occurrence"
        else:
            state = "next occurrence" if row["upcoming"] else "series ended"
        # An ended series is already shown at a past date, so only a live one can hide a missed one.
        if row["upcoming"] and row["past_count"]:
            noun = "occurrence" if row["past_count"] == 1 else "occurrences"
            state += (
                f"; {row['past_count']} past {noun} still on calendar,"
                f" latest {format_date(row['latest_past'])}"
            )
        line += f" (recurring, {state})"
    return line


@click.command()
@click.option(
    "--input",
    "input_path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=Path(__file__).parent / "data" / "Tasks.ics",
    show_default=True,
    help="Calendar export to read.",
)
@click.option(
    "--today",
    type=click.DateTime(["%Y-%m-%d"]),
    default=None,
    help="Treat this date as today (defaults to the actual date).",
)
def main(input_path, today):
    """List every task on the calendar, sorted by date."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    today = today.date() if today else date.today()
    rows = collect_tasks(input_path, today)

    print(f"Found {len(rows)} tasks:")
    for row in rows:
        print(format_task(row, today))


if __name__ == "__main__":
    main()
