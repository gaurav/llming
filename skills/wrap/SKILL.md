---
name: wrap
description: Wrap up a piece of work — record durable lessons in the right agent/docs file, add missing tests, commit and push outstanding branches, and suggest follow-up issues. Use when the user says "wrap up", "/wrap", "we're done here", or is finishing a work session.
---

Wrap up the work done in this session. Four things to do, **in this order** — sections 1 and 2
write files, so committing before them would leave that work stranded. Step 0 first establishes
whether there is anything for them to act on.

## 0. Check what has actually changed

Across several PRs it is easy to lose track of when this last ran, and to invoke it at the end of
work that a *previous* run produced. Sections 1 and 2 are the expensive part of this skill, so
find out before paying for them.

```bash
git fetch --prune --quiet    # ahead/behind counts are only as fresh as the last fetch, and a
                             # branch whose remote is gone shows [origin/x: gone] only after a
                             # fetch that prunes — a plain fetch leaves the stale ref in place
git status --porcelain
git branch -vv
git log --oneline @{u}..     # only on a branch that has an upstream
```

`git branch -vv` lists every local branch with its upstream and ahead/behind counts; a branch
showing no `[origin/...]` marker simply has no upstream, and asking such a branch for unpushed
commits exits 128 with `fatal: no upstream configured`.

**Report the evidence, not a verdict.** "Working tree clean, every local branch tracking a live
upstream and none ahead of it, none behind after a fresh fetch" is three facts the user can
correct. "There is nothing to do" is a claim this check cannot actually support — see below.

The middle fact is about **every** branch in `git branch -vv`, not just the one you are on:
section 3 pushes any local branch that is ahead, so a clean `main` says nothing about the feature
branch sitting three commits ahead of its upstream. It is also about *having* an upstream, not
just being level with one: a branch that has never been pushed is not ahead of anything, and
section 3's rule about asking before creating an upstream is precisely the work a gate reading
"nothing is ahead" would skip. A branch with no `[origin/...]` marker fails this fact.

The third fact comes from the behind counts in `git branch -vv` *after* the fetch above, which is
what the gate actually needs; `--quiet` hiding which refs that fetch moved doesn't affect it.

**When all three hold, say so, note that a previous run has likely already covered this, and skip
sections 1–3** — but still run section 4, and do not treat this as the end of the skill. Offer to
go ahead with 1–3 anyway in one line, and if the user asks, run them: they know what they did
outside this session, and you do not.

**Section 3's open-PR check survives the skip.** Everything else in that section is about work you
are doing now, and on this path there is none — but a description goes stale when a push happens,
and the push that got the branch into this state was the *previous* run's. That is the case with
nobody left to notice it: this run has nothing to make stale, so it says nothing, and the run that
did make it stale has ended. Ask the shallow question anyway before section 4.

**So does section 3's last part, what a push doesn't carry.** A clean tree and level branches say
nothing about gitignored files, and those are what it looks for. With no work from this session to
start from, look for the files that the branch's recent commits and the repo's docs cite.

A clean tree does **not** prove there is nothing owed, so do not over-apply this:

- A lesson or a test can still be missing from work that was already committed — by hand, or by
  an earlier run that recorded none.
- Section 4 costs almost nothing and is often the reason someone re-runs this skill.

**Divergence is a finding too, in the other direction.** A dirty tree you did not cause, or
commits on the remote you do not have, belongs here rather than at section 3 — it is much cheaper
to raise before writing tests than after. Name it and ask; section 3's rule about leaving other
people's changes alone then just applies to what you have already surfaced.

If the fetch fails — offline, no auth — say "remote state not checked" and carry on with local
state. It is a note, not a blocker.

## 1. Record durable lessons

Ask: did this session turn up something a future agent would need to be told again? Only
non-obvious things — not what the code, git history, or existing docs already say.

Where it goes, in order of preference:

1. A `docs/` file for the source/subsystem, referenced from an agent file if it isn't already.
2. The nearest directory-specific agent file, under the name the repo already uses (`AGENTS.md` or
   `CLAUDE.md`). Never add a `CLAUDE.md` to a repo that uses `AGENTS.md`: Claude Code then reads
   it instead of the `AGENTS.md` files, without saying so
   ([docs](https://code.claude.com/docs/en/memory#agents-md)). A rule goes in a subdirectory's file
   only if nobody can break it without first opening a file there. Claude Code loads a
   subdirectory's `AGENTS.md` when it Reads a file in that directory, not when it creates one or
   runs a command, so a rule guarding one of those stays in the root file.
3. The root `AGENTS.md` / `CLAUDE.md` — for repo-wide rules, and for information needed to
   understand how the code in this repo works that doesn't belong to any one directory.

Keep agent files small: prefer one line pointing at a docs file over a paragraph inline. If nothing
durable came up, say so and move on — do not invent a lesson.

## 2. Add missing tests

Find the behavior this session changed that no test covers, and **write those tests** — this is work
to do, not a list to propose. Run them.

- Default to writing them. Follow the repo's existing test conventions and put each one where that
  repo's layout says it goes.
- Ask first only when a test is genuinely large or complicated — it needs a heavyweight fixture, a
  full pipeline run, network access, or a big refactor to make the code testable. Name what makes it
  expensive and let the user decide.
- Skip a test whose only form would be flaky or meaningless — a timing benchmark with an arbitrary
  threshold, an assertion that just restates the implementation. Say you skipped it and why; don't
  write a bad test to fill the slot.
- If everything that changed is already covered, say so and move on.

## 3. Commit and push

Do this **after** sections 1 and 2, so the lessons and tests they wrote are included.

Re-run `git status` here: sections 1 and 2 have written files since step 0 looked, and those
files are the ones this section exists to commit. Which branches exist and which have an upstream
still holds from step 0; don't re-run that. **Ahead counts do not hold** — the commit you are
about to make moves the checked-out branch past what step 0 counted, so re-read `git branch -vv`
after committing before reporting any unpushed count below.

Invoking this skill is authorization to commit and push **the work of this session**:

- Commit the session's outstanding changes, following the repo's commit conventions, and push.
- **Never stage a secret** — `.env`, `*.pem`, `id_rsa`/`id_ed25519`, `.netrc`, `token.json`,
  `client_secret*.json`, `credentials*`, or any file you can't tell is free of one. Stage files by
  name rather than `git add -A`, so one can't slip in. A secret showing as untracked (`??`) rather
  than ignored is one commit away from GitHub: say so and ask before adding it to `.gitignore`.
- **Anything not from this session** — stray edits, unrelated files, a dirty tree you didn't cause —
  gets reported and left alone. Ask before touching it.
- **Never push to `main` or the repo's default branch without asking**, even for session work. Say
  what would be pushed and wait.
- If a branch has no upstream, say so and ask before creating one.
- If the user has said not to push unasked, honour that: report each branch and its unpushed commit
  count, and stop.

**If the branch has an open PR, pushing to it is what makes its description stale** — so say so
before moving on. `gh pr view --json number,url,title,body` and ask only the shallow question: does
the body still describe what the branch now contains? One line if not, naming the PR and suggesting
`pr-update`. Do **not** rewrite it, and do not go diff-hunting to decide: judging a description
against the change is `pr-update`'s Steps 3–5, it is a more careful pass than there is time for
here, and doing it badly at the end of a session is worse than saying it needs doing. No PR on the
branch means skip this silently — plenty of work never gets one.

### What a push doesn't carry

The user may work on several computers, and only what is pushed reaches the others. Before they
leave this one, find the files the work relies on that will stay behind: a cited count, a run's
output, a one-off download. The work is this session's, or, when step 0 skipped sections 1–3, what
the branch's recent commits and the repo's docs cite.

```bash
git status --porcelain --ignored --untracked-files=normal   # `!!` = ignored, `??` = untracked
# the files inside one `!!` folder; pass the path exactly as the line above printed it
git -C "$(git rev-parse --show-toplevel)" \
  ls-files --others --ignored --exclude-standard -- tool/data/
```

The first command lists an ignored folder as a single line (`!! tool/data/`), so `.venv/` costs one
line, not thousands; `--untracked-files=normal` keeps it that way when the user's
`status.showUntrackedFiles` is `all`. Its paths are relative to the repo root, which is why the
second command runs from there. List the files inside only the folders the work used. Look in the
session's scratch directory too, which no `git` command sees. Leave out what plainly rebuilds itself
(`.venv/`, `__pycache__/`, build output).

Leave secrets out as well: anything matching the list under "Never stage a secret" above, and any
file you can't tell is free of one — ask the user about those rather than guess. Nothing rebuilds a
secret, yet the steps below would ask the user to copy it to Dropbox or the cluster, which spreads
it; the user moves those their own way. Don't open it either: whatever you read lands in the
Claude Code session logs, so the secret would end up there too. Check only that the tool's README
says how to make a new one, such as an `env.default` to copy and where each value comes from. If
it doesn't and an `env.default` exists, add that line to the README. If there's no `env.default`,
you can't write one without opening the secret, so ask the user for the variable names and where
each value comes from instead.

For each file that's left:

- **A committed script rebuilds it**: check that whatever cites the file says how to run that
  script, and add the line if not.
- **Nothing rebuilds it**: say that it won't reach the other computers, and ask the user to copy it
  to the HPC cluster or their Dropbox. Never read or write either yourself, even though Dropbox is a
  folder on the local disk. Once it's copied, record beside whatever cites the file which computer
  it was made on and where it went: a path on the cluster, or a path *inside* Dropbox, since the
  Dropbox folder sits in a different place on each computer. Name the computer as the user named it
  (`scutil --get ComputerName` on a Mac; elsewhere, ask the user what they call it), not by
  `hostname`, which can change with the network.
- **In a repository shared with other people**, a path in the user's Dropbox or on their cluster
  account means nothing to them, so ask where such a file should go instead.

Commit and push any line this adds. The push rules above hold even when step 0 skipped the rest of
this section: never push to the default branch without asking, and ask before creating an upstream.
If nothing is left, say so in one line.

## 4. Suggest follow-up issues

Loose ends, deferred fixes, things noticed but out of scope. One line each, numbered, so we can
reference them in follow-up conversation.

Naming something as a follow-up is a thinking tool, not a prediction — plenty of these turn out to
belong in the current PR once written down, and that's a good outcome, not a scope failure. Write
each one so it works either way: specific enough to file as an issue, specific enough to just do.

For each, say where it probably belongs, using the same bar as the `copilot-review` and `pr-update`
skills: fold it into the current work when it's small, needs no testing independent of what's
already there, and is thematically connected; file it otherwise. Anything needing planning or
discussion becomes an issue, unless deferring it would substantially change this work's code — then
do it now rather than twice. "Somewhat awkward to do here" is not grounds to defer.

**Mark the blockers separately.** An item that doesn't fit the current work can still be one the
work isn't honestly finished without — behaviour that's wrong under some real circumstance, an error
path that loses work or data, or documentation that misdescribes what shipped. List those first and
say plainly that they block, because the rest of this list reads as optional and they are not. Size
is not severity: too big to do now is a reason to hand it over, never a reason to call it minor.

A blocker named only in this summary dies with the session, which is worse than not noticing it —
it was seen, and then lost. If the work has an open PR, **offer to add the blocking items to its
description** as `- [ ]` checkboxes; that is where `pr-update` finds them and forces a decision on
each the next time it runs. Appending means reading the current description and writing the whole
thing back with `--body-file`, because `gh pr edit` replaces the body and a freshly composed one
drops whatever a human wrote.

Before offering a follow-up issue, check it isn't already tracked, the way the `github-issues` skill
describes. An existing issue is a link in this list, not a new one, and that skill says whether it
may be edited to cover what you found or only commented on.

**Do not file, create, or start any of them.** Offer `gh issue create` for the ones the user wants
tracked, and the checkboxes above the same way, and wait to be told which. If the user pulls one
into the current PR instead, that is new work — do it, then run section 3 again.

Keep the whole output short. Bullets, not prose.
