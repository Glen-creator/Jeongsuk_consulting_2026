#!/bin/bash
# 매일 새벽 3시에 자동 백업하는 launchd 작업 설치
set -e

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PYTHON="$(which python3)"
PLIST_NAME="com.joro.backup"
PLIST_PATH="$HOME/Library/LaunchAgents/$PLIST_NAME.plist"

if [ -x "$ROOT/.venv/bin/python" ]; then
  PYTHON="$ROOT/.venv/bin/python"
fi

cat > "$PLIST_PATH" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>$PLIST_NAME</string>
  <key>ProgramArguments</key>
  <array>
    <string>$PYTHON</string>
    <string>$ROOT/scripts/backup.py</string>
  </array>
  <key>WorkingDirectory</key>
  <string>$ROOT</string>
  <key>StartCalendarInterval</key>
  <dict>
    <key>Hour</key>
    <integer>3</integer>
    <key>Minute</key>
    <integer>0</integer>
  </dict>
  <key>StandardOutPath</key>
  <string>$ROOT/logs/backup.log</string>
  <key>StandardErrorPath</key>
  <string>$ROOT/logs/backup.err.log</string>
</dict>
</plist>
EOF

mkdir -p "$ROOT/logs"
launchctl unload "$PLIST_PATH" 2>/dev/null || true
launchctl load "$PLIST_PATH"

echo "✅ 매일 새벽 3시 자동 백업 설치 완료"
echo "   백업 위치: $ROOT/backups/"
