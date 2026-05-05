#!/bin/bash
# Mac 부팅 시 조로 대시보드 자동 시작 설정
# 사용법: bash scripts/install_launchd.sh
# 해제: bash scripts/uninstall_launchd.sh

set -e

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PYTHON="$(which python3)"
PLIST_NAME="com.joro.dashboard"
PLIST_PATH="$HOME/Library/LaunchAgents/$PLIST_NAME.plist"

echo "📍 프로젝트 경로: $ROOT"
echo "🐍 Python: $PYTHON"

# 가상환경 사용 권장: ROOT/.venv가 있으면 그걸 사용
if [ -x "$ROOT/.venv/bin/python" ]; then
  PYTHON="$ROOT/.venv/bin/python"
  echo "✅ .venv 발견, 가상환경 Python 사용"
fi

mkdir -p "$ROOT/logs"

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
    <string>$ROOT/app.py</string>
  </array>

  <key>WorkingDirectory</key>
  <string>$ROOT</string>

  <key>RunAtLoad</key>
  <true/>

  <key>KeepAlive</key>
  <true/>

  <key>StandardOutPath</key>
  <string>$ROOT/logs/stdout.log</string>

  <key>StandardErrorPath</key>
  <string>$ROOT/logs/stderr.log</string>

  <key>EnvironmentVariables</key>
  <dict>
    <key>PATH</key>
    <string>/usr/local/bin:/usr/bin:/bin:/opt/homebrew/bin</string>
  </dict>
</dict>
</plist>
EOF

echo "📝 plist 작성 완료: $PLIST_PATH"

# 기존 로드되어 있으면 언로드
launchctl unload "$PLIST_PATH" 2>/dev/null || true

# 로드
launchctl load "$PLIST_PATH"

echo ""
echo "✅ 설치 완료!"
echo "   서버가 백그라운드에서 자동 시작됩니다."
echo "   접속: http://localhost:5500"
echo ""
echo "📌 크롬 즐겨찾기에 추가하려면:"
echo "   1. 크롬에서 http://localhost:5500 접속"
echo "   2. ⌘D 눌러서 즐겨찾기 추가"
echo ""
echo "🛑 중지하려면:  bash scripts/uninstall_launchd.sh"
echo "📜 로그 보기:    tail -f $ROOT/logs/stderr.log"
