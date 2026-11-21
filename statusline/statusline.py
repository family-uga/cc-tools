#!/usr/bin/env python3
"""Claude Code status line: session cost | context usage | 5-hour limit | weekly limit."""
import json
import sys
import time

GREEN = "\033[38;5;114m"    # session cost
CYAN = "\033[38;5;80m"      # 5-hour window
MAGENTA = "\033[38;5;176m"  # weekly window
BLUE = "\033[38;5;111m"     # context window (normal)
YELLOW = "\033[38;5;221m"   # context window >= 70%
RED = "\033[38;5;203m"      # context window >= 90%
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


def tokens(n):
    """Compact token count: 950 -> '950', 112100 -> '112k', 1000000 -> '1M'."""
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}".rstrip("0").rstrip(".") + "M"
    if n >= 1000:
        return f"{n / 1000:.0f}k"
    return str(n)


def context(data):
    """Context window usage, e.g. 'ctx 11% 112k/1M'. Turns yellow at 70% and red at 90%."""
    pct = (data or {}).get("used_percentage")
    if pct is None:
        return f"{BLUE}ctx --{RESET}"
    color = RED if pct >= 90 else YELLOW if pct >= 70 else BLUE
    used = data.get("total_input_tokens") or 0
    size = data.get("context_window_size") or 0
    detail = f" {DIM}{tokens(used)}/{tokens(size)}{RESET}" if size else ""
    return f"{color}ctx {pct:.0f}%{RESET}{detail}"


try:
    d = json.load(sys.stdin)
except Exception:
    d = {}

cost = (d.get("cost") or {}).get("total_cost_usd") or 0
limits = d.get("rate_limits") or {}

parts = [
    f"{GREEN}${cost:.2f}{RESET}",
    context(d.get("context_window")),
    window("5h", limits.get("five_hour"), CYAN),
    window("wk", limits.get("seven_day"), MAGENTA),
]
print(f" {DIM}│{RESET} ".join(parts))
