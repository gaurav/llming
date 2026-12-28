# Skills

Coding agent skills, kept in this repo so they can be shared across machines and carried from
project to project. They span both work and home use.

Each skill's `SKILL.md` says what it does and when an agent should reach for it — that frontmatter
`description` is written *for the agent*, as trigger text. This file is the other half: why the
skill exists, what I was actually trying to solve, and what I'd do next. That's the part that
isn't recoverable from the skill itself.

- **copilot-review** — pins the repeated steps and my triage preferences so an agent doesn't
  re-derive them on every PR.
- **github-issues** — a rule rather than a task: correct your own stale issue instead of commenting
  under it, never rewrite anyone else's, and close anyone else's only through a PR.
- **github-milestones** — my milestone scheme, so an agent tells a bucket from a deadline, leaves
  untriaged issues alone, and doesn't treat a soft release date that has passed as an alarm.
- **sync-docs** — a broad use-your-judgement pass that rechecks every documentation claim against
  the code.
- **pr-update** — keeps the PR honest about what shipped: rewrites the title and description against
  the diff each round, and moves anything durable into the repo so the description stays short.
  Opens the PR, as a draft, when I ask for one.
- **wrap** — gets what the agent has worked out into the repo before the session is wiped, and
  checks first whether a previous run already did. Also flags files that won't reach my other
  computers, and keeps secrets out of both commits and copies.
- **pr-orient** — the start-of-session counterpart to `wrap`: merges the base in so the PR is
  mergeable again, pushes that, and ends with a code review and a ranked list of what to do next.

## copilot-review

Reviewing Copilot's comments is the same dozen steps every time, and an agent working them out
from scratch on each PR gets them subtly wrong. This pins down the procedure *and* my preferences:
check the suppressed comments too, expect some comments to be stale (a Claude review usually lands
first and has already fixed things), and close out every thread so the PR is clear for human review
unless something genuinely needs a person to look again.

No repeat-run check here, and unlike `pr-update` that isn't a decision I had to make — a previous
run leaves its record on the PR itself. Threads it handled are resolved, and the ones it declined
carry the reply saying why. So a human can see whether another run is wanted before starting one,
and an agent that starts one anyway finds most threads already resolved and does almost nothing.
The state the other two skills have to derive from git is, for this skill, just visible.

It is also the one skill here that files an issue without asking me first. `pr-update` and `wrap`
offer their follow-ups and wait, because an issue born at the end of a session needs enough context
written into it to make sense later, and I want to see that before it exists. An issue deferred from
a Copilot comment starts with that context: a specific comment on a specific line of a specific PR.
The skill requires the issue to carry all of it — the comment link, a permalink at the head commit,
and the code fragment pasted in, since a link to a line that has since moved explains nothing — so
it should be understandable cold. If one ever isn't, that is the reason to make this skill ask too.

## github-issues

The only rule in a directory of tasks. An issue I wrote that has gone out of date should be edited
until it is accurate, with whatever it still asks for that no longer belongs there split out into a
new issue — and an issue anyone else wrote should never be edited, whatever permissions I hold on
the repository. The first half is about how issues are read. Nobody reads the comments under a wrong
description before acting on it, so a correcting comment leaves the wrong thing in the place people
look. The second half needs no justification beyond stating it, but agents do not infer it: admin
rights on a repository read as permission to fix anything in it. "Edited" means the words: body and
title. Triage — labels, assignees, milestone, project — stays allowed on anyone's issue, because it
is easy to undo and shows in the timeline, where the author can object to it. Reopening an issue or
an unmerged PR is allowed for the same reason, and because a wrong reopen fails the right way: the
thing goes back on the list and gets looked at again.

Closing follows from the second half but is not quite the same rule. Someone else's issue can be
closed, but only by a `Closes #N` in the pull request that resolves it, never directly. A direct
close that turns out to be wrong is one nobody sees — the bug just stops being tracked until it is
rediscovered — whereas a closing keyword puts the claim in front of a reviewer, beside the change
it rests on, and leaves a link behind.

That argument holds for my own issues too, so the keyword is the preferred route for those as well.
Adding it to an unmerged PR needs no permission, even when it is a different PR from the one being
worked on, and the skill had to say so explicitly: an agent once closed my issue directly because
its last item had landed on another PR's branch and the keyword "wouldn't fit". A closed issue
backed by unmerged work stays closed if the PR is abandoned. Closing directly is kept for catching
up with work that already merged unconnected, done with a comment on the issue, since the comment
records why and a report in the terminal is easy to miss. Closing for any other reason (obsolete,
superseded, won't-do) asks me first, except in very obvious cases.

All of it is what an agent does unasked, and I can overrule any of it for a single issue. That
clause exists because of duplicates: read strictly, the rules would have an agent close my detailed
issue in favour of someone else's thin one, mine being the only one it is allowed to close. The
better issue stays open whoever wrote it, the other gets a comment suggesting it be closed, and if
the case is obvious the agent asks me rather than waiting on a comment nobody may answer. One
escape hatch seemed better than a rule per case.

The one standing exception to "never edit" is tests, where the project's own docs allow them.
Babel's BabelTests run only from an issue's description, never from a comment, so the alternative
was a sub-issue per report that existed only to carry its tests, out of the reporter's sight. How to
add them is left to the project: other people and agents work on those issues without this skill,
and a second copy of the rule here would come to disagree with theirs. The skill keeps only what
holds anywhere, which is that the author's words stay as they are and what someone undid, whether an
added test or a change to their words, stays undone. The first of those gives way to a change the
project's rule names, because the harness runs the author's own tests too: one that can't work keeps
the issue failing for good, whatever is added below it. It gives way only when the test is clearly
what's broken, since a test that fails because the bug is real looks much the same, and "fixing"
that one makes the issue assert the wrong behaviour under its author's name.

Editing my own issue asks first only when the edit is major — the issue is about something different
afterwards, or is being split. Minor edits just happen and get reported in a line. The line between
them is left to the agent's judgement on purpose: I expect it to be drawn wrongly sometimes, and an
agent asking me to confirm a typo fix is a real example to refine the wording with, which a rule
written in advance would not be. Either way I see something, which also tells me the skill fired.

Why a skill and not a line in a `CLAUDE.md`: in #20 I said an ambient writing convention is not
skill-shaped, on the grounds that nobody would ever type `/cite-provenance`. That still holds. What
makes this one different is that it applies at
a moment with a name — *about to change an issue* — rather than every time durable text gets
written, and a moment with a name is something a `description` can describe. Whether that is enough
to actually trigger it is the open question, and the skill is the experiment: if it turns out not to
fire, the answer is a hook rather than better prose, and #32 records what that costs.

Measuring that means comparing the sessions that changed an issue against the sessions that loaded
the skill: a session in the first list and not the second is a miss. The first list only sees the
`gh` CLI, so it is a floor, and only sessions started after the install on that machine count. The
greps, and the ways they have already gone wrong, are in `CLAUDE.md`.

The other skills that touch issues — `copilot-review`, `pr-update` and `wrap` — each point at this
one by name at the moment they would file one, which is also where the look-for-an-existing-issue
check lives, so it is written once. Those pointers are a second route to the rule, and a confound
for the experiment: a load that happens inside one of those skills says the pointer worked, not the
description.

## github-milestones

My milestones do two different jobs, and an agent that sees only the titles and due dates can't
tell which is which. Buckets (Critical, Needed soon, Needed later, Not urgent, Upstream) are
priorities, and mostly undated. Release and date milestones are the contents of an upcoming
release, and their due dates are approximate: around the start of next month, not that exact day. So
most of my milestones are past due most of the time. That isn't neglect, but it reads that way to
anything that takes a due date at face value. The skill carries the scheme from machine to machine.
It also records the default that a milestone is a release: its issues get built, published as a
GitHub release, and then the milestone is closed. That holds unless a repository says it uses a
Project instead.

The canonical bucket list lives in `MILESTONES.md` in
[gaurav/milestones](https://github.com/gaurav/milestones), the tool I'm building to keep on top of
all this. The skill points there rather than keeping its own copy, so a change to the buckets is
made once.

Two restraints matter more than the scheme itself. First, an agent shouldn't milestone an issue
unless the milestone is obvious. My triage picks up anything without a milestone, and a guessed
bucket hides the issue from that triage. Second, due dates get suggested, never edited.

An agent can't tell a hard date from a hopeful one, so the skill doesn't ask it to. What it can see
is the pattern: which release comes next, and which are bunched together. A date in the past has
stopped carrying that information, so the skill suggests a replacement, keeping releases in order.
It does so in one list, and only when the session is about milestones. Otherwise every session that
put an issue on a milestone would turn into a report on which ones are overdue.

It is a separate skill rather than more of `github-issues`, even though the two meet whenever an
issue is filed. `github-issues` fires at one moment, *about to change an issue*, and is partly an
experiment in whether a description naming a single moment is enough to make a skill trigger.
Most of the milestone rules bite at moments that don't involve changing an issue: cutting a
release, closing a milestone, choosing what to work on next. A description stretched to cover all
of those would describe two skills, and it would change what that experiment measures partway
through. The cost of keeping them apart is that filing an issue has to load both. `github-issues`
points here at both of the places where milestones come up, the same way the other skills point
at `github-issues`.

Checking whether it fires works the same way as for `github-issues`, with the same caveat that the
first list is a floor; the greps are in `CLAUDE.md`.

Where it might go next: a triage skill that works through the unmilestoned issues with me, which is
the other half of the "leave it unmilestoned" rule.

## sync-docs

My first attempt at a broad *use-your-judgement* skill rather than a fixed procedure. The bet: in
most of my repos the documentation is small next to the code it describes, so a single pass can
plausibly recheck **every** claim in the docs against the source — by reading the code, or by
actually running the relevant script or test.

It was also an experiment in LLM use itself: a deliberately big, ambitious goal, to see whether an
agent could take it on without getting lost in the weeds or burning the whole token quota.

Status: seems to work well, but lightly used. I've held off partly on a hunch that it costs a lot
of tokens for the return — a hunch I haven't actually tested. It also hasn't been tried on a repo
like Babel, where LLM-written documentation has grown large enough that "check everything in one
pass" may simply not hold.

Where it goes if it earns it:

1. A regular check-in during development — before cutting a release, recheck the documentation more
   thoroughly than a human review would, accepting that a non-exhaustive pass still catches the
   small discrepancies that accumulate.
2. A brake on LLM overdocumentation. The same read-everything pass is well placed to notice where
   documentation has become unclear or duplicative, and to suggest compressing, reorganising or
   trimming it.

## pr-update

Called `update-pr` until November 2026. Under that name it was lost among Claude Code's own
`update` and `upgrade` commands. Install it as `pr-update`, like any other skill:
`ln -s ~/code/llming/skills/pr-update ~/.claude/skills/pr-update`. For a while my machines kept the
link named `update-pr` to cover the habit of typing the old name. The `/` menu still listed
`/pr-update`, and the name of the link made `/update-pr` run it too. Replace any `update-pr` link,
whether it is that alias or an install from before the rename that still points at
`skills/update-pr`:
`rm ~/.claude/skills/update-pr && ln -s ~/code/llming/skills/pr-update ~/.claude/skills/pr-update`.
A plain `mv` keeps the link's old target, so it only works for the alias.

A PR title becomes a line in my release notes. The description gets read during review and again
when I write that line, and then never — so it is the *worst* place for the *why* of a change to
survive, and the repo is the right one. Both drift: the title is written when the branch is one
commit old and the description when I still remember everything, and neither gets revisited as the
work turns into something else.

So this skill exists to be run repeatedly, not once at the end — every time a round of work lands.
It rewrites both against the actual diff rather than against the agent's memory of the session,
which is the specific failure it's guarding against: an agent asked to summarise a PR will happily
describe the three approaches it tried, when only the last one shipped.

Deliberately *no* equivalent of `wrap`'s step-0 gate here, which took a round of getting wrong to
see: the commonest way a description goes stale is a previous `/wrap` having committed and pushed,
which leaves exactly the clean tree such a gate would stop on. The staleness this skill fixes lives
in the diff against the base branch, not in uncommitted work.

Running it repeatedly has a failure mode of its own: accretion. Each run reads the existing body,
keeps what still looks true, and adds this round's news, and no single one of those edits is
unreasonable. After five rounds on one long PR the description said the same test count in four
places, explained the project's premise back to its own maintainer, and had started narrating its
own revision history: *the figure above is now superseded*. So the skill says rewrite rather than
append, each fact exactly once, and treats a fact repeated across two sections as the signal to
merge instead of patching.

Then the same failure arrived at a scale that rule could not touch: a 58,000-character description,
every part of it well written, most of it collapsed history, an account of the testing, and a
*third* copy of documentation already in that repo's README and code comments. The fix was a
different location, not better prose. Nobody reads a PR description except during review and when
writing a changelog line, so anything needed at any other time goes into the repo first — code
comment, `CLAUDE.md`, docs — and the description links to it. The body has a budget of about 5,000
characters, with an escape hatch rather than a hard cap: a cap gets gamed or broken silently, and a
bare principle gets agreed with and ignored. The budget counts collapsed text, because the previous
rule said churn *goes in a `<details>` block* and the model complied — 17,000 characters of
compliant collapsed text. The rule meant to bound the body had become the mechanism for growing it,
which is worth remembering the next time a rule gives an agent somewhere to put things.

The audience line was wrong in a way that reads as right. "Write for someone with no context"
produces paragraphs arguing for a premise the reviewer already holds — on a PR to an upstream
maintainer, their own project explained back to them. They have no context on *this change*; they
have plenty on everything around it.

The description opens with an abstract: a paragraph or three on what is in the PR and why it
matters, above every heading, ending in the `Closes #N` lines. The real reason is that I read PRs in
a tool that renders every section collapsed, so a description whose first line is a heading opens
as a wall of folded triangles and tells me nothing. That makes the abstract the one part guaranteed
to be read, and the rest of the rule follows from that: it cannot live inside a `<details>`, cannot
say "as described below", and cannot cite a figure whose provenance is three sections down. This is
a property of *my* reader and not of GitHub, in case the tool changes and the rule looks arbitrary.

Three things in the old body are treated as stale until checked, because a skill designed to run
repeatedly will otherwise re-assert them forever, each run's confidence borrowed from the one
before. **Numbers:** anything a reader could recount gets approximated, and the ones that *are* the
claim — test outcomes, benchmarks, versions — say where and at which commit they were measured, so
the next run can notice they predate three commits. Test counts are in the first group: knowing the
suite has exactly 221 tests, or that a PR added 33, was almost never useful, and keeping the figure
exact was a steady source of churn. Only a failure or a skip is worth an exact number.
**Cross-references:** every `#N` gets re-checked, after a paragraph on how two other PRs related to
this one survived several rounds past both merging — unless the round was too small to change the
body, because a lookup per reference on every small run was mostly wasted and I'd rather accept the
odd issue going stale unnoticed. The exception is a reference whose state the body asserts, such as
"stacked on #33": that changes when other work lands, not when this PR does, so a quiet PR says
nothing about it. **Claims about the code:** a description saying a validator "now runs on every
`.base` file" was written from intent, and a review found it walking half of them. Nothing in the
diff flags a sentence like that, so each load-bearing claim is confirmed against the code as it
stands or cut down to what can be.

Closing keywords got a rule of their own after a description said, roughly, that the PR stacked on
it fixed an issue. GitHub doesn't parse the sentence. Any *close*, *fix* or *resolve* (in nine
fixed forms) followed by an issue reference counts as this PR closing that issue. So merging the
first PR closed an issue that belonged to the second. The skill now describes other PRs and issues
with verbs GitHub ignores. After every post, it checks `gh pr view --json closingIssuesReferences`,
the list GitHub will actually act on, rather than grepping the body: a grep would have to copy
GitHub's parsing rules, and would drift from them unnoticed. The list also shows what is *missing*,
an issue the abstract claims to close that no keyword reaches. It has two blind spots, though:
commit messages, and any PR whose base isn't the default branch. Four such PRs of mine with keywords
had an empty list, and a fifth listed one issue, so the list can't be read either way there. For
those the skill falls back to a deliberately loose grep for the nine words and has the agent read
each hit, so a false match costs a glance rather than a missed keyword.

The checkbox pass is the part I'd have skipped by hand. TODO lists in a description rot in both
directions — items ticked off that got reverted later, items never added because they surfaced
after the description was written — and the skill forces a decision on each one: do it here, drop
it, or file it.

A ticked box is the part that took a second look. There are two kinds of checkbox in my
descriptions — to-dos the PR owes before merging, and readiness checks that show it can merge — and
`- [x]` is the wrong final form for both. A description states the final state, and a ticked box is
a piece of the PR's history left standing in it. So the skill dissolves every one: a finished to-do
is just part of the change and gets described, or not, like the rest of it; a finished readiness
check becomes a verification record, in the description and, where the repo has a place for one, in
a changelog line or an SOP, because "this kind of change was checked by these people" is worth more
to the next release than to this PR. Open items stay `- [ ]`, since that list is what
`copilot-review`, `wrap` and prcoder all write to.

Two rules hold that together. The agent never ticks a box: its own work goes straight to prose, so
a tick only ever means a person said so. And for a sign-off only a person can give, it asks me who
and when rather than inferring it — I checked whether the body's edit history could answer that, and
it cannot, because every edit made through my `gh` login is recorded as mine, the agent's included.

The hard-wrapping rule is the one an agent breaks by reflex, because everything else it reads is
wrapped at 80 columns and GitHub turns each of those newlines into a line break. The skill says
don't wrap in the first place, and reaches for `npx prettier --prose-wrap never` only when text has
to survive verbatim — the root `CLAUDE.md` has the story of the unwrapper script it replaced.

Opening a PR is the one thing the skill does differently depending on who started it. The first
version said "no PR? stop and ask", because a PR is a record on GitHub that outlives the decision:
a branch the agent made on its own initiative may end up folded into an earlier PR, or never need
one. Agents read that as *never* create a PR, and asked me to confirm after I had typed `/update-pr`
myself. The distinction that was missing is who decided. If I typed `/update-pr`, or asked for a
PR, the decision is made; an agent that chose to run it after a round of work still asks. So does
one I asked to *update* a PR that turns out not to exist: that request assumed a PR, so the likelier
story is the wrong branch checked out, and a second PR is the wrong fix. Either way the PR
is created as a draft and stays one, because I review every PR myself before it is marked ready,
and a draft keeps anyone else from picking it up meanwhile. Those two rules are ambient — a session
can open a PR with no skill firing at all — so they live in the user `CLAUDE.md` under `settings/`,
and the skill carries only the mechanics. A separate `github-pr` skill to collect how I do PRs
didn't seem worth it: there is no moment with a name that `pr-update` doesn't already own, and
whatever lands in a PR description is cheap to overwrite with another run of it.

## wrap

Three jobs at once.

The mechanical one: there are things I always want done before stopping — no stray commits or
uncommitted changes left behind, and a moment's thought about how the code just written could be
tested.

The substantive one: over a long session the agent builds up a picture of how some corner of a tool
works, how I think about it, and how I'd like it to work. All of that evaporates when the session
ends, so `wrap` gets it written into the repo first — before I start the next task fresh, or stop
for the night.

And the third: it's an explicit signal that the session is about to be wiped. If the agent has a
warning to raise or something it wants me to do, this is its last chance to say so.

The step-0 gate came later, from running this across several PRs in a row and watching it re-do
work a previous run had already done — recording a lesson that was already recorded, hunting for
tests on a diff that was already committed and pushed. Those two sections are the expensive part,
so the skill now looks at the tree and the branches first and says what it found. It reports the
evidence rather than a verdict, because a clean tree genuinely doesn't prove nothing is owed: the
work may have been committed by hand, or by an earlier run that recorded no lesson. I'd rather be
told "clean tree, nothing unpushed" and make that call myself.

The check on what a push doesn't carry came from working on several computers. My global
instructions already say that only what is pushed reaches the others. What to do about a gitignored
file that can't easily be rebuilt only matters at the moment of leaving a computer: ask me to copy
it to the HPC cluster or Dropbox, and record which computer it came from. So that lives here rather
than in instructions loaded on every turn. Claude Code never touches either place itself; Dropbox
is a local folder, so that is a rule rather than a missing permission. The computer is named by
`scutil --get ComputerName` because `hostname` on a Mac can change with the network.

Secrets are the exception to that check, and to committing. Nothing rebuilds a `.env`, so it would
fall straight into "ask me to copy it to Dropbox", which spreads the key to one more place it can
leak from; I move those my own way. The agent doesn't open one either, even to list its variable
names, because whatever it reads lands in the Claude Code session logs. It reads the names from an
`env.default` where there is one, and asks me where there isn't. Spotting a secret is by file name,
plus asking when unsure: a key in a harmless-looking `config.yaml` will get past. A
`permissions.deny` rule doesn't close that gap: it stops the Read tool opening a file, but not a
shell command printing it. `pr-update` and `copilot-review` commit too, and don't yet have the rule
(#59).

## pr-orient

Picking up a branch was the same keystrokes every time: update the branch the PR targets, merge it
into the PR's branch so GitHub stops calling the PR conflicted, then ask for a review to work out
what to do. The target is usually `main`, but not always: a stacked PR targets the branch of the PR
under it, and that is what gets updated and merged. The skill is mostly a way of saving those
keystrokes, and partly an experiment in what else is cheap to check at that moment, while nothing
has been changed yet.

The name carries the push rule. An "orient on this branch" command would imply nothing leaves the
machine, since its job would be reading. "Orient on this PR" means getting in sync with the PR on
GitHub, so pushing the merge is the point and needs no further permission. A force-push never
happens; a rejected push stops and asks with a recommendation. A branch with no PR gets the merge
locally and no push, because nothing yet says it's meant to be on GitHub.

Naming a PR you aren't on means "work on that next", so the skill switches to it rather than
stopping to ask. It refuses only when switching could strand work on this computer (commits on no
remote), carry work across (a dirty tree, an operation in progress) or destroy it (a gitignored file
that the PR's branch tracks, which git overwrites without a word). A fork's PR is
checked out as `<owner>-<branch>`, because a fork's head is often called `main` and under its own
name would land on, and fast-forward, the local `main`. A local branch that tracks the PR's head
under another name is reused, but only after asking if it has commits of its own: a branch stacked
on the PR's with `git checkout -b child origin/parent` has the same upstream, and orienting on the
parent would push the child's commits into the parent's PR. It switches in place rather than adding
a worktree, although in this repo that makes the PR's skills live while I'm on it. The next step is
working on the PR here, and a worktree would hold its branch, so the first `git switch` here would
fail.

Before merging, it checks whether the base has already done the PR's job. On Babel PR #1349
(December 2026), 903 commits behind, all three conflicts were with a PR that had merged two weeks
earlier, did the same thing more broadly and closed the same issue. The right next step was to
close the PR, not to merge into it, and the closed issue would have said so before the merge began.

Four details that are easy to get wrong by hand, and so are spelled out:

- **It merges the PR's base, not `main`.** A stacked PR merging `main` drags in everything the PR
  under it hasn't landed.
- **It previews with `git merge-tree --write-tree` before touching the tree,** so the conflict list
  is in the report even if the merge then stops halfway.
- **Each conflict's resolution gets a line in the merge commit's body.** A merge resolution is the
  part of a branch least likely to be reviewed, so the skill also reads the merge commit's
  `git show --remerge-diff` itself, since `code-review` looks at the PR's diff as a whole.
- **It never leaves a checkout half-merged or switched when something reads it live.** This repo's
  skills are symlinked from the working tree, so a conflicted merge waiting on a question would
  hand every other session a `SKILL.md` full of conflict markers. Conflicted merges there happen
  in a separate worktree, and so does any check run against the base.

It fixes nothing after the merge, apart from mechanical breakage the merge itself caused. The
review's findings, Copilot threads and a stale description all go into the closing list with the
skill that handles each, because which of them to act on is the decision the review was for. That
is also why it doesn't call `pr-update` or `copilot-review` itself, though it could.

### Which checks stayed

The orientation report started as everything cheap to check, to be cut down once it had been used.
After the run on Babel PR #1416 (December 2026):

- **Other open PRs touching the same files is left out.** On that PR, 49 of 85 open PRs shared a
  file with it, nearly all through `config.yaml` and `docs/sources/README.md`. Dropping any file
  touched by more than a tenth of open PRs still left ten, none of them a real conflict risk.
  Running `git merge-tree` against each PR's head would be accurate, but needs every
  `refs/pull/*/head` fetched first.
- **The stale-description check stays,** although it compares commit dates with the body's
  `lastEditedAt`, so a commit made before the last edit but pushed after it slips through. Closing
  that gap needs each commit's push time, which none of the PR fields the skill reads carries. The
  check errs toward silence: the worst case is a `/pr-update` it didn't suggest.
- **The repo's fast checks stay in the default run,** with no flag to skip them, although they are
  the slowest step by far. They are what makes pushing the merge without asking safe. On Babel they
  caught a test the base had added that the branch's new rule failed, which was fixed in its own
  commit before the push.
- **`--no-review` stays opt-in,** for when I want the branch ready but not yet a review's worth of
  tokens spent on it. If it turns out to be the common case, flip the default.
- **Two untried ideas are dropped:** how long the PR has been idle, which the PR page shows at a
  glance, and whether the base's own CI is green, since step 4 now runs a failing check against the
  base in a worktree to tell which side broke it. One is still untried and might be worth adding:
  comments on the closing issues since the PR was last touched.

## Where pr-update, wrap and copilot-review overlap

All three decide what to fix now and what to file for later. The bar is stated in full in
`pr-update` and `copilot-review` and paraphrased in `wrap`, and that duplication is deliberate, not
debt waiting to be factored out. A skill is loaded on its own, so a cross-reference to another
skill's wording isn't reliable at read time — but the real reason is that they are asking different
questions. `wrap` is *we're out of time, write down whatever you need to pick this up later*, so it
errs toward capturing everything and deciding nothing. `pr-update` is *this has to be good enough to
review, and if it isn't, say so*. Expect these to drift further apart, and let them.

What they share is the shape of the decision, and it took a second pass to get right. Testing only
size and scope — small and connected, fix it here; otherwise file an issue — quietly treats "too big
for this PR" as though it settled whether the PR was finished. It doesn't: a missing error case can
be too large to fix in the diff and still be something the PR shouldn't merge without. So there are
two questions: does it fit here, and if not, does the PR ship a defect without it. Only the second
can block, and its bar is deliberately concrete — wrong behaviour under some real circumstance, an
error path that loses work or data, documentation that misdescribes what shipped — because "is this
essential?" is a question an agent answers yes to almost every time, and a blocker list everything
lands on is just a slower issue tracker. `pr-update` and `copilot-review` park a blocker as a
`- [ ]` in the PR body, where `pr-update`'s checkbox pass re-decides it on every run; `wrap` lists
blockers first and says they block.

`pr-update` and `wrap` also both commit, push and think about follow-up issues, and I often run them
back to back, so having one call the other looks like an obvious cleanup. It isn't: the duplicated
mechanics are cheap, the judgement is what differs, and that is the part any factoring-out would
damage. The boundary between them is drawn narrow. `wrap` touches the PR in only two ways, neither a
rewrite: it says the description looks stale, since its own push is what made it stale, and it
offers to append its blockers as checkboxes. The second is the one that matters — before it, `wrap`
would find a blocker and print it to a terminal that was about to be closed, and the PR body is the
only place at hand that survives the session. Deciding whether a body is *wrong* stays `pr-update`'s
job, because it needs the diff read against it and is a worse job done hurriedly at the end of a
session.

## What earns a skill

Context dependent, and deliberately broad. Three rough patterns so far:

- **Something I keep doing by hand** (`wrap`, `pr-update`, `copilot-review`). Centralising it makes
  it reproducible across machines, and gives me one place where improvements can be recorded and
  tracked over time instead of being reinvented each session.
- **An experiment** (`sync-docs`) — either about what tasks an LLM can usefully take on, or about
  LLM use itself. I expect more of these: ticket triage, planning skills.
- **A rule that only bites at identifiable moments** (`github-issues`, `github-milestones`). Ambient
  conventions belong in memory or a `CLAUDE.md`; a rule with a trigger can be a skill, and gets to
  stay out of context until it is needed. Unproven — see that skill's section.

Not every skill here will finish, and that's fine. Some turn out not to be useful. Some get built
just far enough to unblock one project and then set aside for review when there's time. And the
ones that prove genuinely useful tend to leave — the way `process-babel-logs` became a script
inside Babel itself, so the code generating the logs and the code reading them live in one place. I
expect skills to graduate the same way.
