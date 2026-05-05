#!/bin/bash
# GitHub 연동: 첫 push까지 한 번에.
# 사용: bash scripts/setup_git.sh
#
# 전제:
#   1) GitHub에 이미 빈 레포가 있다 (또는 README.md만 있어도 OK)
#      https://github.com/Glen-creator/Jeongsuk_consulting_2026
#   2) 본인 Mac에 git이 설치돼 있다 (Xcode CLT 깔려있으면 자동)
#   3) GitHub 인증이 돼 있다 (없으면 아래 가이드 참고)

set -e

REPO_URL="https://github.com/Glen-creator/Jeongsuk_consulting_2026.git"
GIT_USER_NAME="${GIT_USER_NAME:-Glen}"
GIT_USER_EMAIL="${GIT_USER_EMAIL:-hello.i.am.hoonki@gmail.com}"

cd "$(dirname "$0")/.."

# 깨진/이전 .git 정리 (Cowork 샌드박스에서 만든 잔여물 제거)
if [ -d .git ]; then
  echo "🧹 기존 .git 폴더 삭제"
  rm -rf .git
fi

echo "📦 git 초기화"
git init -b main

git config user.name "$GIT_USER_NAME"
git config user.email "$GIT_USER_EMAIL"

echo "📝 첫 커밋"
git add .
git commit -m "Phase 0+1: 학생 등록/조회 MVP

- Flask + SQLite + HTML 단일 폴더 구조
- 9개 테이블 스키마
- 홈 대시보드 (오늘 일정/마감/이슈/태스크)
- 학생 등록 + 목록 + 상세(프로필 탭)
- 글로벌 자동완성 검색
- launchd 자동 시작 + 자동 백업 스크립트
- Flask test client으로 10개 시나리오 검증 통과"

echo "🔗 원격 저장소 추가"
git remote add origin "$REPO_URL" 2>/dev/null || git remote set-url origin "$REPO_URL"

echo ""
echo "✅ 로컬 git 준비 완료!"
echo ""
echo "이제 GitHub로 push하세요:"
echo "    git push -u origin main"
echo ""
echo "처음 push할 때 인증 요청이 뜨면:"
echo "  • Personal Access Token (PAT) 사용 권장"
echo "    1. https://github.com/settings/tokens → Fine-grained tokens"
echo "    2. 'Jeongsuk_consulting_2026' 레포만 권한 주기"
echo "    3. 비밀번호 자리에 token 붙여넣기"
echo "  • 또는 SSH 키 등록 (한 번만 하면 영구):"
echo "    ssh-keygen -t ed25519 -C \"$GIT_USER_EMAIL\""
echo "    cat ~/.ssh/id_ed25519.pub  → 내용을 GitHub Settings → SSH keys에 추가"
echo "    git remote set-url origin git@github.com:Glen-creator/Jeongsuk_consulting_2026.git"
