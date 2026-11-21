#!/usr/bin/env bash
# Install the cost / rate-limit status line into Claude Code user settings.
set -euo pipefail

SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEST="$HOME/.claude/statusline.py"
SETTINGS="$HOME/.claude/settings.json"

command -v python3 >/dev/null || { echo "python3 is required" >&2; exit 1; }

mkdir -p "$HOME/.claude"
cp "$SRC_DIR/statusline.py" "$DEST"
chmod +x "$DEST"

[ -f "$SETTINGS" ] && cp "$SETTINGS" "$SETTINGS.bak.$(date +%Y%m%d%H%M%S)"

python3 - "$SETTINGS" <<'EOF'
import json, os, sys
path = sys.argv[1]
settings = json.load(open(path)) if os.path.exists(path) else {}
settings["statusLine"] = {
    "type": "command",
    "command": "python3 ~/.claude/statusline.py",
    "padding": 0,
}
with open(path, "w") as f:
    json.dump(settings, f, indent=2)
    f.write("\n")
EOF

echo "Installed $DEST and updated $SETTINGS"
echo "Restart Claude Code (or send a message) to see the status line."
