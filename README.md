# roll-call

Spawn Claude Code agents that know who they are.

Press a key, and a new agent tiles itself into the grid, introduces itself by name,
and takes on its own color. Because they have names, you can send them to talk to
each other:

> *"Michael, go ask Dave about the auth refactor — he's got context on it."*

That isn't roleplay. Claude Code sessions register themselves by name and can message
each other directly, so a named agent is an addressable one.

<!-- TODO: drop a screen recording of the grid here. GitHub renders .mp4 inline. -->

## What you get

- **A key that spawns a named agent.** `cmd+shift+n` claims the next free crew member
  and drops them into the grid.
- **Automatic tiling.** kitty's `grid` layout re-flows every pane on each spawn, so
  four agents become an even 2×2 without a window manager, an accessibility grant, or
  a background daemon.
- **A color per agent.** Each one gets a real Claude Code theme — the mascot, the
  branding, and the prompt border all shift to their hue. Four panes of near-identical
  output stop looking identical.
- **`roster`** — who's on duty, what color, and where, across every terminal on the
  machine.

## The crew

| | Name | Hue | |
|---|---|---|---|
| 🔵 | Dave | blue | *"I'm sorry Dave"* |
| 🟢 | Michael | green | |
| 🩷 | Rosa | pink | |
| 🟠 | Frank | amber | |
| 🔷 | Jarvis | cyan | |
| 🟣 | Nina | purple | |
| 🔴 | Vera | coral | |
| 🟡 | Gus | lime | |

Distinct initials, so `spawn-agent d` is enough to get Dave. Distinct sounds, because
you end up saying these out loud.

## Install

Requires [kitty](https://sw.kovidgoyal.net/kitty/) and Claude Code.

```sh
git clone https://github.com/mylp/roll-call.git
cd roll-call
./install.sh
```

The installer symlinks (never copies), so `git pull` updates your themes in place. It:

- links `spawn-agent` and `roster` into `~/.local/bin`
- links the eight themes into `~/.claude/themes/`
- appends an `include` line to your `kitty.conf`

Restart kitty and press `cmd+shift+n`.

## Usage

```sh
spawn-agent              # next free crew member
spawn-agent dave         # a specific one (prefix match: `spawn-agent d`)
spawn-agent --list       # who's free
roster                   # who's on duty right now
```

| Key | |
|---|---|
| `cmd+shift+n` | spawn the next agent |
| `cmd+alt+←/→/↑/↓` | move between agents |
| `cmd+shift+z` | zoom the focused agent full-window, and back |

### Options

| Variable | |
|---|---|
| `ROLL_CALL_WORKTREE=1` | give each agent its own git worktree, so parallel agents can't switch branches under each other in a shared checkout |
| `ROLL_CALL_CREW` | path to an alternate roster |

## How it works

Three pieces, each doing one thing.

**Names.** `claude -n Dave` sets a session's display name. Claude Code writes every live
session into `~/.claude/sessions/*.json`, so `spawn-agent` reads that directory to see
which crew members are already out — matching on a live pid, since stale files survive a
hard kill. That same registry is what lets agents address each other by name.

**Colors.** Claude Code supports custom themes at `~/.claude/themes/<slug>.json`:

```json
{
  "name": "Dave",
  "base": "dark",
  "overrides": {
    "clawd_body": "rgb(96,150,255)",
    "claude": "rgb(96,150,255)",
    "claudeShimmer": "rgb(141,179,255)",
    "promptBorder": "rgb(71,100,160)",
    "promptBorderShimmer": "rgb(86,130,217)"
  }
}
```

`clawd_body` is the mascot. `claude` is the branding and welcome border. The `*Shimmer`
keys are the second color of the pulse animation. Themes are selected per session with
`--settings '{"theme":"custom:dave"}'`, so nothing global changes and two agents never
fight over the setting.

Only identity colors are overridden. `success`, `error`, `warning` and the diff colors
are deliberately left alone — a red that means "error" should mean that in every pane.

The directory is watched live, so editing a theme repaints running sessions. Tweaking a
palette is a save, not a restart.

**Tiling.** `kitty @ launch --type=window` puts each agent in a new pane, and the `grid`
layout re-flows the rest. No window manager involved.

## Making it yours

Edit `crew.json`, then regenerate:

```sh
python3 tools/generate-themes.py
```

Each entry needs a `name`, a `slug`, a `hue` label, and a base `color`; the generator
derives the shimmer and border ramps from it.

## Compatibility

Custom themes are a supported Claude Code feature, but the specific color keys this
uses — `clawd_body`, `claude`, the `custom:` prefix — are internal and undocumented. I
found them by reading the binary and confirmed them against a live session.

**Verified against Claude Code 2.1.238.** A future release could rename a key, and a
renamed key means that color silently falls back to the default. If the mascot stops
changing color, that's the first thing to check.

The one-time "do you trust this folder?" prompt on a new directory is normal Claude Code
behavior, not something roll-call can skip.

## Not affiliated with Anthropic

A personal side project. "Claude" and "Claude Code" belong to Anthropic.

## License

MIT
