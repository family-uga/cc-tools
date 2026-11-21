# statusline: cost, context and rate limits

A custom [Claude Code status line](https://code.claude.com/docs/en/statusline) that shows four things, each in its own color:

```
$1.23 │ ctx 11% 112k/1M │ 5h 42% ↻2h12m │ wk 17% ↻3d11h
```

| Segment | Color | Meaning |
|---|---|---|
| `$1.23` | green | Total cost of the current session (`cost.total_cost_usd`) |
| `ctx 11% 112k/1M` | blue → yellow (≥70%) → red (≥90%) | Context window used (`context_window.used_percentage`), plus tokens in context / window size. Shows `--` before the first response. It can read a little lower than `/context`, which also estimates messages sent since the last response. |
| `5h 42% ↻2h12m` | cyan | Share of the 5-hour rate-limit window used, plus time until it resets |
| `wk 17% ↻3d11h` | magenta | Share of the 7-day (weekly) window used, plus time until it resets |

## Requirements

- Claude Code with status line support
- `python3` (no other dependencies; `jq` isn't needed)
- A Pro or Max subscription for the rate-limit segments. Without one, or before the first response in a session, those segments show `--`.

## Install

```bash
./install.sh
```

The installer copies `statusline.py` to `~/.claude/statusline.py`, backs up `~/.claude/settings.json`, and sets:

```json
"statusLine": {
  "type": "command",
  "command": "python3 ~/.claude/statusline.py",
  "padding": 0
}
```

## Test without Claude Code

```bash
now=$(date +%s)
echo "{\"cost\":{\"total_cost_usd\":1.23},\"context_window\":{\"used_percentage\":11,\"total_input_tokens\":112100,\"context_window_size\":1000000},\"rate_limits\":{\"five_hour\":{\"used_percentage\":42,\"resets_at\":$((now+7980))},\"seven_day\":{\"used_percentage\":17,\"resets_at\":$((now+300000))}}}" \
  | python3 statusline.py
```

## Known limitations

- Claude Code renders the status line in its own row above the footer, so it can't share a row with the permission-mode indicator (`auto mode on (shift+tab to cycle)`). See [WORKLOG.md](WORKLOG.md).

See [PLAN.md](PLAN.md) for the design and [WORKLOG.md](WORKLOG.md) for how it was built.
