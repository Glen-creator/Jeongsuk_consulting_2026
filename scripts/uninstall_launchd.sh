#!/bin/bash
PLIST_PATH="$HOME/Library/LaunchAgents/com.joro.dashboard.plist"

if [ ! -f "$PLIST_PATH" ]; then
  echo "설치되어 있지 않습니다."
  exit 0
fi

launchctl unload "$PLIST_PATH" 2>/dev/null || true
rm "$PLIST_PATH"
echo "✅ 자동 시작 해제 완료"
