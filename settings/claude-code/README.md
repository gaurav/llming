# Claude Code

My [Claude Code](https://claude.com/claude-code) setup, in two files and one setting:

- `statusline.sh`, my status line: one line under the input box showing the git branch, how much
  context is in use and how close that is to auto-compaction, how much of the 5-hour and 7-day
  quotas is left, and which model and effort level are running.
- `user-CLAUDE.md`, the instructions I give Claude Code in every session on every machine: use
  several commits where they help; write PRs with the `pr-update` skill; open a PR only when I ask
  for one, and always as a draft; record a failed approach in the commit messages and, where someone
  might try it again, in the code or docs as why the code is the way it is now, with an issue or a
  closed PR for anything a commit message can't hold; leave merging a PR to me, after a human has
  reviewed it; switch branches in place rather than make worktrees, unless the repo or a skill asks
  for one or another agent shares the checkout (a subagent stays in the one it was given), and never
  over changes the agent didn't make, its own uncommitted work or an ignored file, and say which
  branch is now checked out; never open a file holding a secret, which would mean rotating it; when
  my password manager's SSH agent locks while the computer sleeps and commit signing or a push
  fails, wait for me rather than making unsigned commits or switching to HTTPS; and read a page I
  will act on from the site or my browser save, never through a fetch proxy. Because I work on
  several computers, Claude Code also treats anything not pushed (a gitignored folder, a scratch
  directory, an installed setting) and its own memory as missing from the others. When we wrap up,
  it records in the repository everything I'd need to carry on elsewhere and pushes it to the
  working branch, never the default one: what was done in commit messages, what is left in the PR
  description, an issue for anything longer, and no progress notes in a README or `CLAUDE.md`. A
  fact true on only one computer stays in its memory, or is told to me where memory can't be
  written. It writes every repository for someone other than me, even a private one only I use,
  saying only what holds in any clone; commits and pushes the script that rebuilds a file a note,
  document or PR relies on, says how to run it, and asks first if that script belongs in another
  repository or this one isn't mine; and reports a missing file as perhaps on another computer
  rather than lost. Installed as `~/.claude/CLAUDE.md`.
- `autoCompactWindow`, set to 600K tokens: how full the context can get before Claude Code compacts
  the conversation. It goes in `~/.claude/settings.json`, so it's under [Install](#install) rather
  than in a file here.

<!-- rumdl-disable MD013 -->

```text
main ⇡1 ♦ ctx 84k (14%) ♦ 5h: 96% until 6:10pm (3h 52m) ♦ 7d: 80% until Tue 8:00pm (3d 5h) ♦ Opus 5.5 [high]
```

<!-- rumdl-enable MD013 -->

## Install

Run the commands below from the root of this repository, wherever it is cloned on the computer
being set up.

The status line:

```bash
cp settings/claude-code/statusline.sh ~/.claude/statusline.sh
```

Then add this to `~/.claude/settings.json`, which isn't committed because it also holds
permissions and other per-machine settings:

```json
"statusLine": {
  "type": "command",
  "command": "bash ~/.claude/statusline.sh"
}
```

It needs `jq` and `git`. The status line updates after Claude's next message.

The auto-compact window, in the same file:

```json
"autoCompactWindow": 600000
```

This applies to every model, including ones released later. Claude Code lowers it to the model's
maximum on a model with a smaller context window. A size saved for one model with `/autocompact`
(kept under `modelSettings` in the same file) takes precedence for that model, so use
`/autocompact` with no value to see what a session is using.

Leave `idleCompaction` out of the file. It's on by default, and [I want it on](#preferences), though
it compacts a session left idle well below this window.

My instructions:

```bash
cp -i settings/claude-code/user-CLAUDE.md ~/.claude/CLAUDE.md
```

Claude Code reads `~/.claude/CLAUDE.md` at the start of every session, in every project, alongside
the project's own `CLAUDE.md` or `AGENTS.md`, so it takes effect in the next session. The installed
file keeps the name `CLAUDE.md` even as my repos move to `AGENTS.md`: a project `CLAUDE.md` stops
Claude Code reading that project's `AGENTS.md`, but the user-level one
[doesn't count](https://code.claude.com/docs/en/memory#agents-md). `-i` asks before overwriting: a
machine may already have one with additions of its own, so compare the two first.

## Known issues

- **The colours are tuned for my Solarized Darker Terminal.app profile** (see
  [`settings/README.md`](../README.md#terminalapp-profile)). Most of them are the terminal's own
  ANSI colours, so they follow whichever profile is in use. The orange and the model colours are
  24-bit, so the terminal must support that.
- **Two yellows mean different things in a quota.** A yellow percentage means over half of it is
  used. A yellow countdown means it's being used faster than time is passing. Both can show at
  once. Pace colouring is on trial, and may yet be dropped or get its own colour or symbol.
- **The branch colour runs `git status` on every update.** That's quick in the repos I use, but
  might not be in a huge one.
- **`user-CLAUDE.md` defers to the [`pr-update`](../../skills/pr-update/SKILL.md) skill** on PR
  titles and descriptions, keeping only a two-line summary for a machine without it. Changing the
  skill's rules means checking that summary still agrees.
- **The context colours assume 400K tokens is the recommended limit.** That's Claude Code's default
  auto-compact window for models with a 1M context window. If it changes, change `ctx_yellow_at`,
  `ctx_orange_at`, `ctx_red_at` and `ctx_alarm_at` at the top of the script to match.
- **Before Claude Code 2.1.336, the context percentage is of the model's maximum**, not of the
  auto-compact window, so it reads lower. The token count and the colours it sets are still right.

## Preferences

What to reproduce on another machine, with or without this script. Every part is separated by a
bright white `♦` (U+2666), which sits at the same height as capital letters in Meslo, unlike `◆`.

**Branch**, first. Its colour shows git state, since this is the only place I see it while Claude
is working:

| State                         | Shown as                                    |
| ----------------------------- | ------------------------------------------- |
| nothing uncommitted           | branch name in cyan                         |
| uncommitted changes           | branch name in yellow                       |
| commits not pushed / behind   | `⇡2` / `⇣1` after the name, in bright white |
| not a git repository          | `no branch`, dimmed                         |

No PR number: Claude Code already shows it.

**Context**: `ctx 84k (14%)`, the tokens used, then the share of the
[auto-compact window](https://code.claude.com/docs/en/model-config#set-the-auto-compact-window)
that is, rounded to a whole percent. The percentage says how close Claude Code is to compacting the
conversation, which it does about 33K tokens below the window: around 94% of my 600K window, but
around 83% of a 200K one. Never the model's maximum, which I don't expect to reach. Without a token
count, or with one small enough to round to `0k`, just the percentage (`ctx 14%`), since a count of
`0k` would be wrong: every session has some context.

The count and the percentage share a colour, set by whichever of these is worse:

| Colour | Tokens in context | Share of the auto-compact window |
| ------ | ----------------- | -------------------------------- |
| green  | under 200K        | under 50%                        |
| yellow | 200K              | 50%                              |
| orange | 300K              | 60%                              |
| red    | 400K              | 75%                              |

From 450K tokens the red is also inverted (a solid red block), whatever the percentage. That is
about 117K before my 600K window compacts, so it's the last call to finish up.

Tokens matter because 400K is where Claude Code compacts by default, to keep long sessions cheaper
and working well, and my own window is larger. So `ctx 420k (70%)` is red: there's room left, but
it's time to finish up. The percentage matters when the window is smaller, as on a model with a
200K maximum, which would otherwise compact while still green. Its steps are lower than a quota's
so that red starts at 150K there, before compaction at around 167K. That also makes a 400K window
turn red early, at 300K.

**Auto-compact window**: 600K tokens, where Claude Code's default is 400K for models with a 1M
context window. Some sessions get into the upper 400Ks, and being compacted unexpectedly is worse
than the extra cost. At 600K it has never happened to me. That should compact at around 567K, since
the documented trigger points for 400K and 1M are both about 33K below the window. (The figures for
200K above assume the same gap, which isn't documented for that size.) 500K might be
enough, but I haven't tried it. The status line's colours do the warning from 400K instead.

**Idle compaction**: left on, which is the default. Separately from the window above, Claude Code
[compacts a session of 200K tokens or more](https://code.claude.com/docs/en/settings-reference#idlecompaction)
(so one that is already yellow) about an hour after its last request, just before its one-hour
prompt cache expires. This is one early compaction I do want. Once the cache has gone, the next
message has to pay to reread the whole conversation, while a summary written before then is cheap.
The notice it leaves, `Compacted while idle, before the prompt cache expired`, also tells me the old
cache is no use any more, so it's the moment to choose: carry on from the summary, or `/clear` and
start afresh.

No notice doesn't mean the cache is still there. Idle compaction doesn't run if the computer sleeps
during that hour, or when the cache lasts only five minutes, as it does by default once a
subscription's included usage runs out. Coming back to a long session then, the choice is mine to
remember: send a message and pay for the reread, `/compact` (which rereads it once too), or
`/clear`.

**Quotas**: `5h: 96% until 6:10pm (3h 52m)`, then the same for `7d:` with the day before the
time (`until Tue 8:00pm (3d 5h)`). The percentage is what's **left**, not what's used. Without a
reset time, just the percentage.

**Pace**: the countdown in brackets turns yellow when I'm using a quota faster than its window is
passing, so at this rate it would run out before the reset. Precisely: when the percentage used is
more than 10 points above the percentage of the window gone. Without the margin it would fire on
the first few messages of every window. Otherwise the countdown is dimmed like the rest.

**Model and effort**: `Opus 5.5 [high]`. The model name is coloured by family, in lighter tints of
the Solarized colours (the originals were too dark): Opus pink `#E86AA0`, Sonnet blue `#62A4E6`,
Fable violet `#9696EB`, Haiku in plain text, anything else dimmed. `[high]` is my usual effort
level, so it takes the model's colour. **Any other level is bright white**, so an accidental change
stands out.

**Colours**, by role. The headers (`ctx`, `5h:`, `7d:`) and the `♦` are bright white. Supporting
text (the brackets, `until …`) is dimmed. Context has its own colours, above. A quota's percentage
is coloured by how much has been **used**: green under 50%, yellow to 75%, orange to 90%, red above.
Orange is a fixed `#F08030` for both, since ANSI has no orange and bright red only looks orange in a
Solarized profile. Red is the terminal's own, in bold. The number shown is what's left, so the
colour warns as the quota runs out.

Tried and rejected:

- **A background-coloured bar**, matching the oh-my-posh prompt, with the warning colours as
  chips. It looked worse than plain text on black.
- **Blinking text** for the last context warning. Claude Code (2.1.348) drops the blink code when it
  draws the status line. Its `refreshInterval` setting could make the script alternate between two
  styles instead, but that would run `git status` every second in every session.
- **Gold separators.** They were mistaken for warnings.
- **Effort as a row of dots** (`•••◦◦`). They looked nice, but I only ever use `high`, so all I need
  is to notice when it isn't.
- **A clickable PR link** (OSC 8). It works in Ghostty but not in Terminal.app, and Claude Code
  shows the PR anyway.

## Next steps

- Decide whether pace colouring is worth keeping, and whether it needs its own colour.
- Check the branch segment's speed in a large repo.
- Recheck the 600K auto-compact window from time to time, such as when a new model comes out. It
  applies to every model, so a new one gets it without anyone deciding that it suits that model.
  Check
  [Claude Code's current default](https://code.claude.com/docs/en/model-config#default-auto-compact-thresholds),
  which Anthropic retunes for each model, and whether my sessions still get into the upper 400Ks. If
  they don't, try 500K or the default. If the default has moved from 400K, the status line's colours
  need to move too (see [Known issues](#known-issues)).
