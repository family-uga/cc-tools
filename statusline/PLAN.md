# PLAN: cost and rate-limit status line

## Goal

Always see, at a glance in the Claude Code UI:

1. The current session's cost
2. Context-window usage (added 2026-11-21, see the follow-up step below)
3. Usage of the 5-hour rate-limit window
4. Usage of the weekly (7-day) rate-limit window

Each one gets its own color so they're easy to tell apart.

## Background

Claude Code can run a user-supplied command to draw a status line. On each update it pipes a JSON object describing the session to the command's stdin, and prints the command's first lines of stdout (ANSI colors allowed) in a row above the footer.

The fields this feature uses:

| Field | Type | Use |
|---|---|---|
| `cost.total_cost_usd` | number | Session cost |
| `rate_limits.five_hour.used_percentage` | number (0–100) | 5-hour window usage |
| `rate_limits.five_hour.resets_at` | epoch seconds | 5-hour reset countdown |
| `rate_limits.seven_day.used_percentage` | number (0–100) | Weekly usage |
| `rate_limits.seven_day.resets_at` | epoch seconds | Weekly reset countdown |

`rate_limits` only appears for Pro/Max subscribers, and only after the first API response in a session.

## Design decisions

| Decision | Choice | Why |
|---|---|---|
| Language | Python 3 (stdlib only) | `jq` wasn't installed and Node wasn't available; `python3` was. JSON parsing and time math are simple in Python. |
| Layout | `cost │ 5h │ wk`, separated by dim `│` | Compact, one line, reads left to right from short-term to long-term |
| Colors | 256-color: green 114 (cost), cyan 80 (5h), magenta 176 (weekly) | Clearly distinct hues that stay readable on both dark and light terminal themes |
| Extra info | Dim `↻` countdown to each reset | A percentage alone doesn't say how long until you get capacity back |
| Missing data | Show `--` instead of failing | `rate_limits` is absent early in a session and on API-key accounts |
| Bad input | Treat as `{}` and still print a line | A status line command should never crash or print a traceback |
| Install | `install.sh` copies the script and merges `statusLine` into `settings.json` | Repeatable setup on other machines; backs up settings first |

## Out of scope (possible follow-ups)

- Turning a percentage red or yellow as it approaches 100%
- Model name, git branch, working directory
- Putting the line on the same row as the permission-mode indicator. Claude Code doesn't support this.

## Steps

1. Check the existing `~/.claude/settings.json` and available tools (`jq`, `node`, `python3`).
2. Write `statusline.py`.
3. Register it under `statusLine` in `~/.claude/settings.json`.
4. Test with sample JSON, both full and empty.
5. Look into placing the line beside the permission-mode indicator.
6. Package it into this repo with an installer, README, plan, and worklog.
7. Follow-up: add a context-window segment, `ctx 11% 112k/1M`. It reads `context_window.used_percentage`, `total_input_tokens` and `context_window_size`. Blue normally, yellow at 70% or more, red at 90% or more. Shows `--` before the first response.
