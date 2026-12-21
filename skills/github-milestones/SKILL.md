---
name: github-milestones
description: How the user's GitHub milestones work — bucket milestones (Critical, Needed soon, Needed later, Not urgent, Upstream) versus release and deadline milestones, when to put an issue on one, how a milestone becomes a release, and when to suggest moving a due date. Use before setting or changing an issue's milestone, creating, editing or closing a milestone, planning or cutting a release, or choosing what to work on next from a repository's milestones.
---

# github-milestones

Milestones come in two kinds, and nearly every mistake with them is treating one kind as the
other: a bucket read as a deadline, or a soft release date read as an alarm.

These are the user's conventions, for repositories where they run the milestones. A repository that
documents its own scheme — or says to track releases in a GitHub Project — in its `CLAUDE.md`,
`CONTRIBUTING.md` or README follows that instead.

## See what a repository has

```bash
gh api "repos/<owner>/<repo>/milestones?state=open" --paginate \
  --jq '.[] | "\(.number)\t\(.title)\t\(.due_on // "undated")\t\(.open_issues) open"'
```

## Buckets

The buckets, what each one means, and the rules for them live in `MILESTONES.md` in the
`gaurav/milestones` repository. Read it before putting an issue in a bucket, touching a bucket
milestone, or suggesting a change to a bucket's due date:

```bash
gh api repos/gaurav/milestones/contents/MILESTONES.md --jq .content | base64 -d
```

If it can't be fetched, say so and leave buckets alone rather than working from the names.

## Release and deadline milestones

Named for a release (`tool-name v1.2`) or a date (`2026aug22`). These are usually dated, but the
date is approximate — "around the start of next month", not that exact day — unless an issue or the
user says it is a hard deadline. In a repository whose last release was v1.1, `v1.2` can simply mean
*the next release, whenever that is*, which still ranks above Needed soon.

Most of these dates drift into the past. That is normal and not an alarm; what to do about it is
under *Suggesting due dates*.

## Milestones are releases

Unless the repository says otherwise, a release milestone's issues are what the release contains.
The release is built from them and published as a GitHub release, after which the milestone is
closed. Closing it is part of that outward-facing step: ask first, as for the release itself.

## Putting an issue on a milestone

Every issue should end up on a milestone — a bucket, or a release it is needed for — but that is
the user's triage to do, not yours. Leave a new or untouched issue unmilestoned unless it is
*clearly* Critical or clearly needed for a particular release — the user's triage workflow picks up
anything without a milestone. A guessed bucket hides an issue from that workflow, which is worse
than no bucket.

```bash
gh issue edit <N> --repo <owner>/<repo> --milestone "<title>"
gh issue create --repo <owner>/<repo> --milestone "<title>" ...
```

Whose issue it is doesn't matter here: setting a milestone is triage, which the `github-issues`
skill allows on anyone's issue.

## Suggesting due dates

**Never change a due date without the user's permission.** Suggest every change a repository needs
in one list — milestone, current date, suggested date, why — and ask once.

Do this when the work is about milestones: planning, releasing, or choosing what to work on next.
Don't raise it when you are only putting an issue on one.

A date in the past doesn't say what to work on next, so suggest a new one:

- **`Critical` and `Upstream`** — today. If nothing on it is open, a later day instead.
- **Releases** — the next release moves to the next business day. Keep later ones in version order
  and spaced out after it: moving them all to the same day loses the order, which is most of what
  the dates say. Do the same for releases that aren't past but are due out of version order or
  within a few days of each other: v1.0 on the 16th and v2.0 on the 17th means v1.0 is the current
  work and v2.0 should be pushed back. Take the gap from the repository's past releases, or a few
  weeks if it has none.
- **A release that is already out** — not a new date. Suggest closing the milestone and moving its
  open issues to the next one. Check before suggesting a date for any release:

  ```bash
  gh release list --repo <owner>/<repo> --limit 20
  ```

- **Named for a date** (`2026dec10`) — moving it would contradict its name. Suggest closing it if
  nothing is open; otherwise ask whether the deadline still stands.
- **Anything else** (`Add tests and cleanup`) — ask whether it still needs a date.

These are defaults: suggest a better day if something you already know points to one. If an issue or
the user has said a deadline is hard, say it is at risk rather than suggesting a new date.

This is about due dates only. Anything else that looks wrong with a milestone, raise as you would
anywhere else.

## Writing a due date

When the user asks for a milestone with a due date, or asks for or agrees to a new date on one, send
`due_on` as **noon UTC** on that day and read it back. GitHub keeps only the date, and a
midnight-UTC timestamp can land on the day before: `2027-01-06T00:00:00Z` was stored as
`2027-01-05T00:00:00Z`, while `2027-01-06T12:00:00Z` was stored as `2027-01-06T00:00:00Z`, the
intended date. GitHub appears to cut the timestamp down to a date in a time zone west of UTC
(probably US Pacific), where midnight UTC is still the previous evening. Noon UTC is the same
calendar day everywhere from UTC-12 to UTC+11, so don't change it back to midnight or to a local
time.

```bash
gh api repos/<owner>/<repo>/milestones -f title="<title>" -f due_on="<YYYY-MM-DD>T12:00:00Z" \
  --jq '"\(.number) \(.title) \(.due_on[:10])"'
gh api -X PATCH repos/<owner>/<repo>/milestones/<N> -f due_on="<YYYY-MM-DD>T12:00:00Z" --jq '.due_on[:10]'
```

Check only the date part of the returned `due_on` (`.due_on[:10]` in jq) against the date asked
for; don't read anything into the time of day it comes back with. If the date is wrong, don't
retry with another time of day: stop and tell the user what you sent and what GitHub returned.

To remove a due date, send JSON `null` with `-F`, not an empty string with `-f`. The read-back
should be `null`.

```bash
gh api -X PATCH repos/<owner>/<repo>/milestones/<N> -F due_on=null --jq .due_on
```
