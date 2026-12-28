This repository holds three unrelated kinds of thing, and the conventions below differ for each:

- **One-off scripts** — small tools solving a single problem, each in its own top-level directory
  (`lookup-mesh-tree-numbers/`, `calendar-cleanup/`). Not worth a repo apiece. Most live on their
  own unmerged branch, so a top-level directory holding nothing but gitignored files — `data/`,
  `__pycache__/`, an emptied-out `tests/` — is a checked-out leftover, not an abandoned tool. Check
  `git branch -a` before concluding a tool is missing.
- **Coding agent skills** — everything under `skills/`, kept here so it can be shared across
  machines. These are prose instructions for an agent, not programs.
- **Settings** — config files for the tools I use, under `settings/` (`settings/README.md` lists
  them), kept here so a setup that works on one machine can be recreated on another.

## Markdown

**Run `rumdl` over any Markdown you are about to commit** — every `.md` file here is linted, and CI
runs the same check on push and pull request:

```bash
uv run rumdl check .          # what CI runs
uv run rumdl check --fix .    # fixes the mechanical ones in place, rewrapping over-long lines
```

Config lives in `pyproject.toml` under `[tool.rumdl]`, so the linter and CI agree by construction.
Two settings are deliberate and worth knowing before you fight them:

- **Prose wraps at 100**, not rumdl's default 80. YAML frontmatter is exempt from the limit
  already, which is what a `SKILL.md` `description:` needs — it is trigger text for an agent and
  has to be one line however long it runs.
- **MD041 is off.** It wants every file to open with a level-1 heading; a `CLAUDE.md` or `SKILL.md`
  opens with instructions rather than a title, so the rule never applies here.

**Read the diff after `--fix`: it can break a paragraph without complaint.** rumdl reads a wrapped
line that happens to start with `#` — an issue reference, say — as a heading, although CommonMark
needs a space after the `#`. `--fix` then "repairs" it into a real one, splitting the sentence
around a new `## N` heading, and a clean re-check hides that anything happened. Reword the sentence
so the `#` falls mid-line.

## README.md and CLAUDE.md

Each kind of thing here is documented by a pair of files, and the split between them is the same
in each case.

`README.md` is the primary documentation, written for a human. It is allowed to get quite long, as
long as what someone needs first is at the top — what this is for, how to run it, what to be
careful about. `CLAUDE.md` takes the extraneous specifics that would bury that: API response
quirks, the shape of some fallback logic, and above all the gotchas that will save time on the next
visit. The test is roughly *when would I want to know this?* — before deciding to use the tool at
all, or only once already elbow-deep in the code. Neither file should restate the other.

## One-off scripts

When creating a Python script, create or update both files described above.
All Python scripts should be runnable with `uv run`.
Use click to provide a simple CLI.
Use logging to provide progress information.
Use tqdm to provide progress bars and completion estimates on long-running loops.
Input and output files should be stored in the `data/` subdirectory.
When running scripts, use tee to write the output into `data/last-run.log`.

Every script directory gets a `README.md` covering four things, in this order: what the tool is for,
how to run it (a copy-pasteable command line), any known issues or limitations to be careful about,
and possible next steps. Write it for someone returning to the tool after six months away — those
four should be readable in a couple of minutes, whatever else the file goes on to say.
Update it whenever the tool's behaviour or CLI changes.

Tests, where a script has them, go in its `tests/` subdirectory. pytest is a dev dependency in the
root `pyproject.toml`, so `uv run pytest` from the repo root runs everything, and CI runs the same
command on every push to `main` and every pull request, on the oldest Python that file allows and on
a recent one. If you change its `requires-python`, change the versions in
`.github/workflows/test.yml` to match. Anything a test imports has to be in that file's `dev` group,
even if the script declares it in its own PEP 723 header. Keep test fixtures out of `data/` — that
path is gitignored, and anything a test needs has to be committed.

## Skills

A skill is a directory under `skills/` containing a `SKILL.md` with YAML frontmatter (`name` and a
`description` saying when to use it). The conventions above are for one-off scripts and do **not**
apply: a skill has no CLI, no `data/` directory, and no run log.

Skills do **not** get a README each — the frontmatter `description` already covers what the skill
does and when to use it, so a per-skill README would only restate it. Instead there is one shared
`skills/README.md` recording why each skill exists, what it's for, and where it might go next: the
things a `SKILL.md` has no room for because it is written for an agent, not for me. Add a section
there when adding a skill.

Name a skill noun-first (`pr-update`, `github-issues`), so it groups by subject in the `/` menu
rather than landing among Claude Code's built-in verbs (`/update`, `/upgrade`, `/review`). The
frontmatter `name:` sets the command the menu shows, and the name of the entry in
`~/.claude/skills/` also invokes the skill. So installing a renamed skill under its old name keeps
that name working as a hidden alias. `skills/pr-update/` was installed as `update-pr` for a while
after its rename, for that reason.

Install a skill onto a machine by symlinking the skill **directory** into `~/.claude/skills/`, not
the `SKILL.md` inside it (`ln -s ~/code/llming/skills/pr-update ~/.claude/skills/pr-update`).
Editing through either path is the same file, so a change made on one machine is live everywhere
the directory is linked. Symlinking the `SKILL.md` alone appears to work and then fails the moment
a skill has anything beside it — the prose arrives, the rest of the directory doesn't, and the
skill's own relative paths resolve to nothing on the machine that needs them.

The symlinks point into this working tree, so **the checked-out branch decides which skills are
live**, in every session on the machine and not just ones in this repo. Check out a feature branch
and its half-edited `SKILL.md` is what every agent runs. Check out a branch that predates a skill
and that skill's symlink dangles: the skill drops out of the listing without an error, and comes
back when the branch does. That is handy for trying a skill before it merges, and it is a trap for
anything that measures whether a skill fires — a session run while the skill was absent looks
exactly like one where it failed to trigger. Leave this checkout on the branch you want live, and
do unrelated branch work in a `git worktree`. A PR you are about to work on belongs here instead,
which is how `/pr-orient` switches to one: a worktree holds its branch, so this checkout can't
switch to that branch until `git worktree remove` frees it.

One symlink per skill, because discovery is one level deep: the loader globs
`~/.claude/skills/*/SKILL.md`, so a directory grouping several skills together is not found and
says nothing about it. Bundling them into one installable unit is a plugin's job — see #32 for the
layout and for when it becomes worth doing.

Prefer a skill that is only `SKILL.md`. Before adding a helper script, check whether an existing
tool already does the job — `gh api graphql --paginate` with a `--jq` filter replaced a 95-line
Python helper in `skills/copilot-review/`, and `npx prettier --prose-wrap never` replaced a
110-line Markdown unwrapper in `skills/pr-update/`. A script that wraps a flag is a script that can
rot, and both of those had already started to: the reimplementation loses on the edge cases the
real tool handles, which for anything file-shaped means silent corruption rather than a crash.
Reach for a script only when nothing installed does the job. If a skill does need one:

- Put it in the skill's `scripts/` subdirectory and make it runnable with `uv run`, declaring any
  dependencies in a PEP 723 header. Prefer the standard library so there are none.
- Reference it by a path relative to the skill directory. Never hardcode an install location like
  `~/.claude/skills/...` — the same skill gets used as a personal, project, and plugin skill.
- Skip click, logging, and tqdm. An agent invokes these non-interactively and reads stdout; plain
  arguments and plain output are easier for it to consume than a CLI framework's.

## Settings

Each tool gets a subdirectory of `settings/` named after the tool, holding its config files. Like
skills, settings have no CLI, `data/` directory, or run log.

**Settings are installed by copying, not symlinking**, unlike skills. Each machine can then
customise its copy. It also means a shell or editor that starts many times a day doesn't depend on
this checkout: a broken branch, a half-finished rebase or a moved repo would otherwise break every
new terminal. The cost is that copies drift, so `settings/CLAUDE.md` says how to check them against
the repo.

`settings/` has one `README.md`/`CLAUDE.md` pair, with a section per tool, like `skills/README.md`.
A tool with more to say can have its own `README.md` in its subdirectory instead (`settings/vim/`),
and `settings/README.md` then just lists it with a link. The README is written so each setup can be
recreated **without** the config file. Not every machine uses the same tools, so the README records
the preferences themselves in plain words. The config file is one way of expressing those
preferences. Edits to a machine's startup files (`~/.zshrc`) are not committed: the README shows the
lines to add instead.

## Checking this machine's CLAUDE.md and vimrc

**Once per session in this repository, before the first commit, run
`bash settings/check-installed.sh`.** It fetches, then compares `~/.claude/CLAUDE.md` and the vimrc
with `origin/main`, whatever branch is checked out. It prints nothing when they match, so say
something only when it does. What to do depends on what it says about the file:

- **Out of date:** offer to install `origin/main`'s version
  (`git show origin/main:<file> > <installed copy>`). The checkout's may be older still.
- **On a branch but not in `origin/main`:** usually nothing, since it was installed from a branch
  that hasn't merged. If that branch's PR has merged or closed, ask whether to install
  `origin/main`'s version.
- **Edited on this machine:** diff it against `git show origin/main:<file>` and ask which way it
  should go, as for any other copy. If it is to be committed, read the file first for anything
  private, as `settings/CLAUDE.md` describes: this repository is public.
- **`~/.vimrc` hides `~/.vim/vimrc`:** show me what is in `~/.vimrc`, and offer to move it out of
  the way (rename it, don't delete it). It's a stray, not a copy of ours, so don't commit it or
  install over it. Any line in it worth keeping goes into `~/.vim/vimrc`.

If the answer is to keep a difference on this machine only, save the differing lines to memory as
accepted, all in one memory named `accepted-setting-differences`. Before asking about a difference,
look for it there, and ask only about lines that aren't accepted already. Otherwise the same
question comes up every session, and a real change gets waved through with it.

When I ask to forget those, delete that memory and its line in `MEMORY.md`, run the check again, and
ask about every difference afresh. When I ask to install the repository's version over a copy, first
show me the lines that only the installed copy has, and ask which to keep. Afterwards, remove from
the memory any line that is no longer in the installed copy. `settings/README.md` tells me about
both.

`~/.claude/CLAUDE.md` is checked because it can change without my noticing: Claude Code and its
agents edit it in place. The vimrc is checked because a stray `~/.vimrc` hides an installed
`~/.vim/vimrc` without a word. Everything else is left out on purpose, the status line and Terminal
profiles included: a machine may keep its own version of those, so they are compared only when that
tool is being changed, as `settings/CLAUDE.md` describes.
