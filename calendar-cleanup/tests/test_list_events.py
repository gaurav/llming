"""Tests for list_events, run against a synthetic fixture calendar.

Every date is asserted relative to a fixed TODAY so the output never depends on
when the suite runs.
"""

from datetime import date, datetime
from pathlib import Path

import pytest
from click.testing import CliRunner

from list_events import (
    calculate_days_until,
    collect_tasks,
    format_days_until,
    format_event_datetime,
    format_task,
    main,
)

FIXTURE = Path(__file__).parent / "fixtures" / "tasks.ics"
TODAY = date(2026, 8, 8)


@pytest.fixture
def rows():
    return collect_tasks(FIXTURE, TODAY)


@pytest.fixture
def by_summary(rows):
    return {row["summary"]: row for row in rows}


@pytest.fixture
def listing(tmp_path):
    """List a calendar made of the given VEVENT bodies, one line per task.

    For cases about one event's dates, which read better beside the assertion than in the shared
    fixture calendar.
    """

    def run(*events, today=TODAY, header=""):
        lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Test//EN", *header.split()]
        for number, event in enumerate(events):
            lines += ["BEGIN:VEVENT", f"UID:inline-{number}@example.invalid"]
            lines += [line.strip() for line in event.strip().splitlines()]
            lines.append("END:VEVENT")
        lines.append("END:VCALENDAR")
        path = tmp_path / "inline.ics"
        path.write_text("\r\n".join(lines) + "\r\n")
        return [format_task(row, today) for row in collect_tasks(path, today)]

    return run


def test_every_task_appears_once(rows):
    """Seven UIDs in the fixture; the modified instance must not add an eighth."""
    assert len(rows) == 7
    assert len({row["summary"] for row in rows}) == 7


def test_rows_are_sorted_by_date(rows):
    starts = [
        row["start"].date() if isinstance(row["start"], datetime) else row["start"]
        for row in rows
    ]
    assert starts == sorted(starts)


def test_one_off_tasks_keep_their_own_date(by_summary):
    assert by_summary["Water the fern"]["start"] == date(2026, 7, 5)
    assert by_summary["Return the library book"]["start"].date() == date(2026, 7, 30)
    assert not by_summary["Water the fern"]["recurring"]


def test_live_series_reports_next_occurrence_not_dtstart(by_summary):
    """The weekly series starts in Aug 2025; showing that would be the old bug."""
    row = by_summary["[R] Tidy the workbench"]
    assert row["recurring"] and row["upcoming"]
    assert row["start"].date() == date(2026, 8, 26)


def test_exdates_are_skipped(by_summary):
    """Aug 12 and Aug 19 are excluded, so Aug 26 is the next one due."""
    start = by_summary["[R] Tidy the workbench"]["start"].date()
    assert start not in (date(2026, 8, 12), date(2026, 8, 19))


def test_expired_series_reports_its_last_occurrence(by_summary):
    row = by_summary["[R] Replace the smoke alarm battery"]
    assert row["recurring"] and not row["upcoming"]
    assert row["start"] == date(2024, 3, 3)


def test_modified_instance_wins(by_summary):
    """The override moves the Aug 13 instance to 4pm and renames it."""
    row = by_summary["[R] Water the tomatoes (moved later)"]
    assert row["start"].date() == date(2026, 8, 13)
    assert row["start"].hour == 16


def test_task_without_dtend_reads_as_a_moment(by_summary):
    line = format_task(by_summary["Call about the bicycle"], TODAY)
    assert "at 2:00pm" in line
    assert "from" not in line


def test_all_day_task_is_labelled(by_summary):
    assert "(all day)" in format_task(by_summary["Water the fern"], TODAY)


def test_recurring_suffixes(by_summary):
    assert "(recurring, next occurrence;" in format_task(
        by_summary["[R] Tidy the workbench"], TODAY
    )
    assert format_task(
        by_summary["[R] Replace the smoke alarm battery"], TODAY
    ).endswith("(recurring, series ended)")
    assert "recurring" not in format_task(by_summary["Water the fern"], TODAY)


@pytest.mark.parametrize(
    "offset,expected",
    [(0, "Today"), (1, "Tomorrow"), (-1, "Yesterday"), (-9, "9 days ago"), (12, "In 12 days")],
)
def test_day_phrasing(offset, expected):
    assert format_days_until(offset) == expected


def test_day_phrasing_handles_missing_date():
    assert format_days_until(None) == "Unknown"
    assert calculate_days_until(None, TODAY) is None


def test_days_until_counts_from_a_date_or_datetime():
    assert calculate_days_until(date(2026, 8, 1), TODAY) == -7
    assert calculate_days_until(datetime(2026, 8, 20, 23, 0), TODAY) == 12


def test_format_event_datetime_without_a_start():
    assert format_event_datetime(None, None) == "Unknown date"


def test_cli_runs_and_lists_every_task():
    result = CliRunner().invoke(
        main, ["--input", str(FIXTURE), "--today", "2026-08-08"]
    )
    assert result.exit_code == 0
    assert result.output.startswith("Found 7 tasks:")
    assert "Water the fern" in result.output


def test_cli_rejects_a_missing_file():
    result = CliRunner().invoke(main, ["--input", "does-not-exist.ics"])
    assert result.exit_code != 0


def test_earliest_task_survives_a_calendar_wide_time_zone(listing):
    """X-WR-TIMEZONE moves the first task back to Jun 30, the day before its UTC date."""
    lines = listing(
        """SUMMARY:Earliest
        DTSTART:20260701T010000Z
        DTEND:20260701T013000Z""",
        """SUMMARY:Later
        DTSTART:20260820T010000Z
        DTEND:20260820T013000Z""",
        header="X-WR-TIMEZONE:America/Los_Angeles",
    )
    assert len(lines) == 2
    assert "Earliest" in lines[0]


def test_task_beyond_the_horizon_is_listed(listing):
    lines = listing(
        """SUMMARY:Renew the passport
        DTSTART;VALUE=DATE:20280820
        DTEND;VALUE=DATE:20280821"""
    )
    assert lines == [" - In 743 days: Renew the passport -- Sun, Aug 20, 2028 (all day)"]


def test_series_starting_beyond_the_horizon_is_listed_at_its_start(listing):
    lines = listing(
        """SUMMARY:Check the passport
        DTSTART;VALUE=DATE:20280820
        DURATION:P1D
        RRULE:FREQ=WEEKLY"""
    )
    assert lines == [
        " - In 743 days: Check the passport -- Sun, Aug 20, 2028 (all day)"
        " (recurring, next occurrence)"
    ]


def test_series_with_every_occurrence_deleted_is_left_out(listing, caplog):
    lines = listing(
        """SUMMARY:Water the cactus
        DTSTART;VALUE=DATE:20260801
        RRULE:FREQ=WEEKLY;COUNT=1
        EXDATE;VALUE=DATE:20260801"""
    )
    assert lines == []
    assert "Leaving out 'Water the cactus'" in caplog.text


def test_expanded_task_can_have_a_duration(listing):
    lines = listing(
        """SUMMARY:Sweep the porch
        DTSTART;TZID=America/New_York:20260810T090000
        DURATION:PT45M
        RRULE:FREQ=WEEKLY"""
    )
    assert "from 9:00am to 9:45am EDT" in lines[0]


def test_day_and_time_are_local_not_the_events_own_zone(listing):
    """1am UTC on Aug 9 is 9pm on Aug 8 in New York, so it is due today."""
    lines = listing(
        """SUMMARY:Put the bins out
        DTSTART:20260809T010000Z
        DTEND:20260809T013000Z"""
    )
    assert lines == [" - Today: Put the bins out -- Sat, Aug 8, 2026 from 9:00pm to 9:30pm EDT"]


def test_next_occurrence_is_chosen_by_local_date(listing):
    """The Aug 8 (UTC) occurrence was yesterday evening here, so the next is this evening's."""
    lines = listing(
        """SUMMARY:Stretch
        DTSTART:20260808T010000Z
        DTEND:20260808T013000Z
        RRULE:FREQ=DAILY"""
    )
    assert "Today: Stretch -- Sat, Aug 8, 2026 from 9:00pm" in lines[0]


def test_tasks_in_different_zones_sort_by_when_they_happen(listing):
    lines = listing(
        """SUMMARY:Second
        DTSTART;TZID=America/Chicago:20260810T093000
        DTEND;TZID=America/Chicago:20260810T100000""",
        """SUMMARY:First
        DTSTART;TZID=America/New_York:20260810T100000
        DTEND;TZID=America/New_York:20260810T103000""",
    )
    assert ["First" in lines[0], "Second" in lines[1]] == [True, True]


def test_time_without_a_zone_is_taken_as_local(listing):
    lines = listing(
        """SUMMARY:Feed the cat
        DTSTART:20260808T180000"""
    )
    assert lines == [" - Today: Feed the cat -- Sat, Aug 8, 2026 at 6:00pm EDT"]


@pytest.mark.parametrize(
    "today,expected",
    [
        (date(2026, 8, 5), "Tomorrow"),
        (date(2026, 8, 6), "Today"),
        (date(2026, 8, 7), "In progress"),
        (date(2026, 8, 10), "In progress"),
        (date(2026, 8, 11), "Yesterday"),
        (date(2026, 8, 12), "2 days ago"),
    ],
)
def test_multi_day_task_is_judged_by_its_whole_span(listing, today, expected):
    """Runs Aug 6-10: an all-day DTEND is the day after the last one."""
    lines = listing(
        """SUMMARY:Paint the fence
        DTSTART;VALUE=DATE:20260806
        DTEND;VALUE=DATE:20260811""",
        today=today,
    )
    assert lines[0].startswith(f" - {expected}: Paint the fence")


def test_recurring_task_in_progress_is_not_skipped(listing):
    lines = listing(
        """SUMMARY:Do the accounts
        DTSTART;VALUE=DATE:20260808
        DTEND;VALUE=DATE:20260813
        RRULE:FREQ=MONTHLY""",
        today=date(2026, 8, 10),
    )
    assert lines[0].startswith(" - In progress: Do the accounts -- Sat, Aug 8, 2026")
    assert "(recurring, current occurrence" in lines[0]


def test_task_ending_at_midnight_is_over_the_next_day(listing):
    lines = listing(
        """SUMMARY:Bake bread
        DTSTART;TZID=America/New_York:20260807T220000
        DTEND;TZID=America/New_York:20260808T000000"""
    )
    assert lines[0].startswith(" - Yesterday: Bake bread")


def test_list_order_follows_the_day_counts(listing):
    """A long task that began first still belongs with today's while it is running."""
    lines = listing(
        """SUMMARY:Long
        DTSTART;VALUE=DATE:20260801
        DTEND;VALUE=DATE:20260811""",
        """SUMMARY:Short
        DTSTART;VALUE=DATE:20260805
        DTEND;VALUE=DATE:20260806""",
    )
    assert [line.split(" --")[0] for line in lines] == [
        " - 3 days ago: Short",
        " - In progress: Long",
    ]


def test_timed_task_ending_on_a_later_day_shows_both_dates(listing):
    lines = listing(
        """SUMMARY:Dry the herbs
        DTSTART;TZID=America/New_York:20260806T090000
        DTEND;TZID=America/New_York:20260811T170000"""
    )
    assert lines[0].endswith(
        "-- Thu, Aug 6, 2026 at 9:00am to Tue, Aug 11, 2026 at 5:00pm EDT"
    )


def test_all_day_task_spanning_days_shows_its_last_day(listing):
    lines = listing(
        """SUMMARY:Paint the fence
        DTSTART;VALUE=DATE:20260806
        DTEND;VALUE=DATE:20260811"""
    )
    assert lines[0].endswith("-- Thu, Aug 6, 2026 to Mon, Aug 10, 2026 (all day)")


def test_task_ending_at_midnight_shows_one_date(listing):
    lines = listing(
        """SUMMARY:Bake bread
        DTSTART;TZID=America/New_York:20260807T220000
        DTEND;TZID=America/New_York:20260808T000000"""
    )
    assert lines[0].endswith("-- Fri, Aug 7, 2026 from 10:00pm to 12:00am EDT")


def test_zone_label_matches_the_end_time_across_a_clock_change(listing):
    lines = listing(
        """SUMMARY:Age the cheese
        DTSTART;TZID=America/New_York:20261031T090000
        DTEND;TZID=America/New_York:20261102T170000"""
    )
    assert lines[0].endswith("to Mon, Nov 2, 2026 at 5:00pm EST")


def test_past_occurrences_still_on_the_calendar_are_counted(listing):
    """Jul 25 was deleted; Jul 18 and Aug 1 were not."""
    lines = listing(
        """SUMMARY:Mow the lawn
        DTSTART;VALUE=DATE:20260718
        RRULE:FREQ=WEEKLY
        EXDATE;VALUE=DATE:20260725"""
    )
    assert lines == [
        " - Today: Mow the lawn -- Sat, Aug 8, 2026 (all day) (recurring, next occurrence;"
        " 2 past occurrences still on calendar, latest Sat, Aug 1, 2026)"
    ]


def test_one_past_occurrence_reads_as_singular(listing):
    lines = listing(
        """SUMMARY:Service the boiler
        DTSTART;VALUE=DATE:20250731
        RRULE:FREQ=YEARLY
        EXDATE;VALUE=DATE:20250731"""
    )
    assert lines[0].endswith(
        "(recurring, next occurrence; 1 past occurrence still on calendar, latest"
        " Fri, Jul 31, 2026)"
    )


def test_ended_series_does_not_count_past_occurrences(listing):
    """Its last occurrence already shows as old, so a count would only add noise."""
    lines = listing(
        """SUMMARY:Water the seedlings
        DTSTART;VALUE=DATE:20260701
        RRULE:FREQ=WEEKLY;COUNT=3"""
    )
    assert lines[0].endswith("(recurring, series ended)")
