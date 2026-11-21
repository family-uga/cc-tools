#!/usr/bin/env python3
"""Claude Code status line: session cost | 5-hour limit | weekly limit."""
import json
import sys
import time

GREEN = "\033[38;5;114m"    # session cost
CYAN = "\033[38;5;80m"      # 5-hour window
MAGENTA = "\033[38;5;176m"  # weekly window
DIM = "\033[2m"
RESET = "\033[0m"


def until(resets_at):
    """Format seconds until an epoch timestamp as e.g. '2h13m' or '3d4h'."""
    if not resets_at:
        return ""
    secs = max(0, int(resets_at - time.time()))
    d, rem = divmod(secs, 86400)
    h, rem = divmod(rem, 3600)
    m = rem // 60
    if d:
        return f"{d}d{h}h"
    if h:
        return f"{h}h{m:02d}m"
    return f"{m}m"


def window(label, data, color):
    if not data or data.get("used_percentage") is None:
        return f"{color}{label} --{RESET}"
    pct = data["used_percentage"]
    left = until(data.get("resets_at"))
    reset = f" {DIM}↻{left}{RESET}" if left else ""
    return f"{color}{label} {pct:.0f}%{RESET}{reset}"


try:
    d = json.load(sys.stdin)
except Exception:
    d = {}

cost = (d.get("cost") or {}).get("total_cost_usd") or 0
limits = d.get("rate_limits") or {}

parts = [
    f"{GREEN}${cost:.2f}{RESET}",
    window("5h", limits.get("five_hour"), CYAN),
    window("wk", limits.get("seven_day"), MAGENTA),
]
print(f" {DIM}│{RESET} ".join(parts))
