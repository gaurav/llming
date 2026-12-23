# settings

Settings for the tools I use, kept here so a setup that works on one machine can be recreated on
another. Each tool's config files live in a subdirectory named after the tool, and are copied into
wherever that tool reads its config (or imported, for tools like Terminal.app). They're copied,
not symlinked, so each machine can customise its own, and so a broken checkout of this repo can't
break a new terminal.

**Copies drift.** When working on a tool here, compare its installed copy with this repo first. If
they differ, decide whether the machine's change is worth keeping here, and strip anything
private (tokens, hostnames, internal tool names, paths) before committing it. `CLAUDE.md` has the
commands.

**Claude Code checks two of them for me**, `~/.claude/CLAUDE.md` and the vimrc, once in each session
in this repository. When I choose to keep a difference on one machine, it saves that to its memory
there and stops asking. If it seems to have that wrong:

- **See every difference, whatever it remembers.** `bash settings/check-installed.sh` never reads
  the memory. For the lines themselves, run
  `git show origin/main:settings/claude-code/user-CLAUDE.md | diff - ~/.claude/CLAUDE.md`.
- **Start the choices again.** In a session in this repository, say "Forget the setting differences
  I've accepted on this machine, and check again". It asks about each one afresh. No settings file
  changes, so this is the one to try first.
- **Go back to the repository's version.** Say "Install the repository's `user-CLAUDE.md` here, but
  show me what would be lost first".

Losing the memory altogether is harmless: it just asks again.

So far there are settings for five tools:

- [`oh-my-posh/`](#shell-prompt-oh-my-posh): my zsh prompt.
- [`terminal-app/`](#terminalapp-profile): my Terminal.app profile.
- [`vim/`](vim/README.md): my Vim setup: Vim's own defaults, the mouse on, and the terminal's
  colours.
- [`claude-code/`](claude-code/README.md): my Claude Code status line (git branch, context and
  quota use, model), the instructions every Claude Code session gets, and how full the context can
  get before it's compacted.
- [`git/`](git/README.md): my Git settings (the ones Git's own developers use) and my global
  ignore file, without the name, email and signing key that each machine sets for itself.

The first two are described in sections below. The others have their own `README.md` in their
directory.

## Shell prompt (oh-my-posh)

My terminal prompt, `gaurav-custom` (a working name until it settles), as an
[oh-my-posh](https://ohmyposh.dev/) theme. It started as powerlevel10k's two-line "classic" layout
and is being tweaked from there. I moved because p10k is no longer getting new features
and is hard to configure by hand, while oh-my-posh is one JSON file. The
[Preferences](#preferences) section describes the prompt without any oh-my-posh syntax, so it can
be rebuilt in p10k or in whatever tool comes next.

```text
╭─ ~/D/llming/settings   main ⇡1 +1 !2 ?1 ······ took 2m 10s, finished 2:03:43am   ✘ 1   3.9.6 ─╮
╰─ ▶
```

It's not used on every machine yet. Machines where p10k already works keep it for now.

### Install

Run the commands below from the root of this repository, wherever it is cloned on the computer
being set up.

```bash
brew install jandedobbeleer/oh-my-posh/oh-my-posh
mkdir -p ~/.config/oh-my-posh
cp settings/oh-my-posh/* ~/.config/oh-my-posh/
```

Then in `~/.zshrc`, set `ZSH_THEME=""` so Oh My Zsh doesn't draw a prompt of its own, and add
this at the end:

```zsh
eval "$(oh-my-posh init zsh --config ~/.config/oh-my-posh/gaurav-custom.omp.json)"
```

Open a new tab to see it. Editing the JSON takes effect at the next prompt, with no reload needed.
The glyphs need a [Nerd Font](https://www.nerdfonts.com/). Ghostty has the symbols built in.
Terminal.app needs one set as the profile's font (I use MesloLGM Nerd Font:
`brew install --cask font-meslo-lg-nerd-font`).

### Known issues

- **The colours need a 24-bit colour terminal.** Ghostty is one. Older versions of Terminal.app
  aren't, and there the hex colours come out approximated. If the grey-blue bar looks wrong in
  Terminal.app, check with `printf '\e[48;2;84;110;122m  #546E7A  \e[0m\n'`.
- **No instant prompt or background git status.** p10k draws a cached prompt before `.zshrc` has
  finished loading, and gets git status from a background daemon. oh-my-posh does neither: it runs
  `git status` before every prompt. That's quick in the repos I use, but it might not be in a huge
  one. The fix is the top-level `"async": true`, which draws the prompt at once and fills in
  slow segments afterwards.
- **The Python version can be the wrong one in uv projects.** The segment asks pyenv, then
  whichever `python3` is on the `PATH`. It never looks at a project's `.venv`, so a uv project
  pinned to another Python shows the system version instead.
- **The Java segment is untested**, since it was set up without a JDK installed. On a Mac with no
  JDK, the `/usr/bin/java` placeholder may pop up an "install Java" dialog when the prompt runs it.
  That only happens in a folder with Java files.
- **On a narrow window, line 1's right side disappears** when it doesn't fit beside the left side.
  The red `▶` still shows that a command failed.
- **Testing changes from a shell that already runs oh-my-posh** needs care: see `CLAUDE.md`.

### Preferences

These are what to reproduce, whatever the tool.

**A blank line** comes before the prompt, separating it from the last command's output. It goes
when the prompt collapses (see *Transient prompt*), and a new window doesn't start with one.

**Line 1, left**, opening with a `╭─` frame:

1. A lightning bolt, only when running as root.
2. The current path, with `~` for home. Past 30 columns, the leading folders shrink to their first
   letter (`~/D/llming/settings/oh-my-posh`). The current folder is bold.
3. Git: branch, then `⇣n` behind / `⇡n` ahead, `*n` stashes, `~n` files with merge conflicts,
   `+n` staged, `!n` unstaged (including files added with `git add -N`), `?n` untracked. Each
   count is hidden when it is zero.

The segments share one background bar. They are divided by small text-height angles, `›`
on the left and `‹` on the right (U+203A and U+2039). The full-height Nerd Font powerline arrows
looked too big. The left group ends in a solid powerline arrow (U+E0B0), and the right group
begins with its mirror image (U+E0B2).

**The gap** between the two sides is filled with dots (`·`) in the frame colour.

**Line 1, right**, from left to right:

1. How long the previous command took, which is always shown instead of a clock. A quick command
   shows just the duration (`450ms`). One taking **3 seconds or more** is highlighted and gains its
   finish time: `took 2m 10s, finished 2:03:43am`.
2. `✘ n`, the exit code, only after a failed command.
3. The Python, Node or Java version, only inside a project in that language, with no virtualenv
   name.
4. `user@host`, only over SSH or as root.

A `─╮` frame closes the right side. If line 1 doesn't fit the window, the right side is hidden.

**Line 2**: `╰─ ▶`, a filled triangle. `❯` was too tall, and the small `▸` hard to spot. It is
in the prompt colour (orange in every palette), used nowhere else so the live prompt stands out,
and in the error colour after a failed command.
The cursor goes after it.

**Transient prompt**: once a command runs, its two-line prompt collapses to just `▶ command` in
muted green, or muted red if it failed. The blank line before it goes too. The scrollback holds
commands and output rather than repeated status lines, and only the live prompt is bright, while the
colour still makes old prompts easy to find.

**Colours** are chosen by role. All text on the bar is **one colour**. Colour is kept for things
worth noticing:

| Role       | Used for                                                            |
| ---------- | ------------------------------------------------------------------- |
| `bar`      | segment background                                                  |
| `text`     | everything on the bar: path, branch, duration, versions, user@host  |
| `sep`      | the `›` / `‹` separators                                            |
| `frame`    | `╭─`, `─╮`, `╰─` and the filler dots                                |
| `prompt`   | the live `▶`                                                        |
| `error`    | exit code, live `▶` after a failure, conflict count                 |
| `warn`     | slow duration, unstaged count, root bolt                            |
| `ok`       | staged count                                                        |
| `info`     | untracked count                                                     |
| `old_ok`   | `▶` in the scrollback                                               |
| `old_err`  | `▶` in the scrollback after a failure                               |

The theme has several palettes that fill these roles, all meant for a black background. The
default is *tokyo-night*. The others are *charcoal* (neutral greys), *gruvbox* (warm),
*catppuccin* (pastel) and *lean* (no bar, text straight on black). `export POSH_PALETTE=<name>`
switches the current shell to another, from its next prompt.
`zsh ~/.config/oh-my-posh/preview-palettes.zsh` draws the prompt in every palette so they can be
compared.

**In p10k**, `p10k configure` gets the layout close with these choices: *Classic* style,
*Unicode*, *Angled* separators, *Sharp* heads, *Flat* tails, *Two lines*, *Dotted* connection,
*Full* frame, *Transient prompt: Yes*, and no time. The rest needs `~/.p10k.zsh` edits:

- `POWERLEVEL9K_COMMAND_EXECUTION_TIME_THRESHOLD=0` to always show the duration.
- `POWERLEVEL9K_PROMPT_CHAR_OK_VIINS_CONTENT_EXPANSION='▶'` for the triangle.
- `POWERLEVEL9K_SHORTEN_STRATEGY=truncate_to_unique` for path shortening. It is close to, but not
  the same as, the first-letter shortening here.
- The colours above.

### Next steps

- Find the theme a real name to replace `gaurav-custom`.
- Check the git segment's speed in a large repo. If it lags, set the top-level `"async": true`.
- Bring over the `~/.p10k.zsh` from the Terminal.app machines, so both versions sit side by side.
- Once a JDK or a Python version manager is installed, check that the Java and Python segments
  report the right versions.

### Current choice, and ideas to try later

The current setup is the *tokyo-night* prompt palette in the **Solarized Darker** Terminal.app
profile. It may well be good enough to keep. If not, these are the ideas to try, probably each in
its own PR:

- **A *solarized* prompt palette**: neutral grey text on a dark bar, with Solarized's accent
  colours for errors, git changes and slow commands, and the orange `▶` kept. It would match the
  terminal the way *tokyo-night* was meant to match Tokyo Night Darker.
- **Neutral text in *tokyo-night***: keep its accents, but replace its lavender text (`#C0CAF5`)
  with neutral grey. Lavender text is what made the Tokyo Night Terminal profile harder to read,
  and the same tint is on the prompt's bar.
- **The runners-up**: *charcoal* (already neutral text) and *gruvbox* were the next favourites
  after *tokyo-night*. `export POSH_PALETTE=charcoal` tries one in the current window.

## Terminal.app profile

`terminal-app/Solarized Darker.terminal` is the Terminal.app profile I use, and the default:
Solarized colours on a black background, with MesloLGM Nerd Font 13 pt so the prompt's icons
render. What I like about it is that text stays neutral grey, and colour only appears where it
means something (red executables, cyan directories, and so on). Two colours differ from stock
Solarized, because it assumes its own dark blue background rather than black. Bright black is
Solarized's base01 grey (`#586E75`) instead of the background tone, which vanished on black. The
selection is a lighter teal (`#2E4F5A`) so selected text stands out. The window opens at 110×28,
because line 1 of the prompt hides its right side when it doesn't fit, which happened often at the
default 80 columns. Inactive windows turn slightly see-through and blurred.

`terminal-app/Solarized Dark.terminal` is the profile it was derived from, kept for comparison.
Solarized Darker differs from it in:

- the black background, replacing Solarized's `#042029`
- inactive windows at 70% opacity, not 50%
- the window size, the font size, and the bright black and selection colours described above
- a cursor in Solarized's base1 (`#93A1A1`), brighter than Solarized Dark's `#475B62`

`terminal-app/Tokyo Night Darker.terminal` was tried as a match for the prompt's *tokyo-night*
palette, and Solarized Darker won. It uses
[tokyonight.nvim](https://github.com/folke/tokyonight.nvim)'s "night" colours on black.
Tokyo Night's lavender text (`#C0CAF5`) tinted everything blue and was harder to read. Even with
that changed to neutral grey (`#D0D0D0`), Solarized Darker was preferred. It also changes bright
black (`#565F89`) and the selection (`#33467C`). Everything else was copied from Solarized Darker.

### Install

Install MesloLGM Nerd Font (`brew install --cask font-meslo-lg-nerd-font`), then quit and reopen
Terminal: a profile imported before Terminal has seen its font comes in with no font, and the
prompt's icons show as boxes. Then double-click a `.terminal` file. Terminal imports it and opens a
window with it. To make it the default, go to Terminal ▸ Settings ▸ Profiles, select it, and click
**Default**.

### Known issues

- **Colours in the prompt look slightly darker than their hex values**, e.g. `#546E7A` measured
  as RGB(72, 99, 110). It's still the same hue, so it isn't the 256-colour fallback. It's most
  likely macOS colour management or the inactive-window transparency.
- **New windows can look blurry for about half a second** on a 1× (non-Retina) display. It
  happens with every profile, so it isn't caused by these settings. See
  [#55](https://github.com/gaurav/llming/issues/55) for what has been ruled out and what to try
  next.

### Next steps

- Decide whether to keep Tokyo Night Darker and Solarized Dark, now that Solarized Darker is the
  default again.
- A prompt palette to match this profile: see
  [ideas to try later](#current-choice-and-ideas-to-try-later).
