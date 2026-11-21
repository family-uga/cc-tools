# WORKLOG: cost and rate-limit status line

Built with Claude Code (Claude Opus 5.5) on a WSL2 Linux machine running Claude Code 2.1.330.

## 2026-11-21

### 1. Requirements

Request: show the session cost, the 5-hour reset percentage, and the weekly reset percentage in the status bar, in three different colors. The request also asked whether those three were enough.

Answer given: they cover cost and limits, but a percentage doesn't say when capacity comes back. So a reset countdown was added to each limit segment.

### 2. Environment check

```
$ cat ~/.claude/settings.json
{ "theme": "auto" }
$ which jq node python3
/usr/bin/python3        # jq and node not installed
$ claude --version
2.1.330 (Claude Code)
```

Result: there was no existing status line to merge with, and Python 3 was the scripting option available.

### 3. Script: `statusline.py`

- Reads the JSON from stdin and falls back to `{}` if parsing fails.
- Cost: `cost.total_cost_usd` formatted as `$X.XX`, in green (`38;5;114`).
- 5-hour: `rate_limits.five_hour`, in cyan (`38;5;80`).
- Weekly: `rate_limits.seven_day`, in magenta (`38;5;176`).
- `until()` turns `resets_at` (epoch seconds) into `Nm`, `NhMMm`, or `NdNh`, shown dimmed after `↻`.
- Missing windows show `5h --` / `wk --`.
- Segments are joined with a dim `│`.

### 4. Registration

The following was added to `~/.claude/settings.json`, keeping the existing keys:

```json
"statusLine": { "type": "command", "command": "python3 ~/.claude/statusline.py", "padding": 0 }
```

### 5. Testing

Sample input with all fields present (`resets_at` set 2h13m and about 3.5 days ahead):

```
$1.23 │ 5h 42% ↻2h12m │ wk 17% ↻3d11h
```

Empty input `{}`:

```
$0.00 │ 5h -- │ wk --
```

The ANSI escape codes were checked with `cat -v`. The output was correct in both cases.

### 6. Follow-up request: same row as "auto mode on (shift+tab to cycle)"

Asked to show the line to the right of the permission-mode indicator.

Research: the official docs (<https://code.claude.com/docs/en/statusline>) say:

> The status line renders in its own row above the built-in footer badges and doesn't replace them.

There's no setting to merge the rows or change alignment, and the documented stdin schema has no permission-mode field to re-render it ourselves. Outside fullscreen mode, system notifications share the status line's row on the right side.

Outcome: not possible. The line stays on its own row directly above the mode indicator. This is listed as a known limitation in the README.

### 7. GitHub setup and packaging

- Generated a dedicated ed25519 key `~/.ssh/id_ed25519_github` and added an `~/.ssh/config` entry for `github.com`.
- Pinned GitHub's host key in `~/.ssh/known_hosts`. Its fingerprint `SHA256:+DiY3wvvV6TuJJhbpZisF/zLDA0zPMSvHdkr4UvCOqU` matches GitHub's published value.
- Created the `statusline/` directory in `family-uga/cc-tools` with:
  - `statusline.py`: the script
  - `install.sh`: copies the script, backs up settings, and merges the `statusLine` entry
  - `README.md`: usage and install
  - `PLAN.md`: design
  - `WORKLOG.md`: this file

### 8. Follow-up request: add context usage

- **Request:** show context-window usage, like `/context` (112.1k / 1m, 11%), in the status line.
- **Research:** <https://code.claude.com/docs/en/statusline> documents the `context_window` object on stdin:
  - `used_percentage` and `remaining_percentage`, which can be `null` early in a session
  - `total_input_tokens`
  - `context_window_size`
  - `current_usage`

  The docs recommend `used_percentage` as the simplest accurate value. It counts input tokens only, so it can read slightly lower than `/context`, which also estimates messages sent since the last response.
- **Change:** new segment after the cost, e.g. `ctx 11% 112k/1M`:
  - Blue below 70%, yellow from 70%, red from 90%.
  - The token detail is dimmed.
  - Shows `ctx --` when the value is `null` or missing.
- **Tests** (checked with `cat -v`):

  | Input | Output |
  |---|---|
  | full sample | `$1.23 │ ctx 11% 112k/1M │ 5h 42% ↻2h12m │ wk 17% ↻3d11h` |
  | 75% of 200k | yellow `ctx 75% 150k/200k` |
  | 93% of 200k | red `ctx 93% 186k/200k` |
  | `null`, `{}`, invalid JSON | `ctx --`, no crash |
- **Installed:** copied the script to `~/.claude/statusline.py`. The settings entry was unchanged and already points there.
- **Docs:** updated README and PLAN. The context segment was removed from PLAN's out-of-scope list.
