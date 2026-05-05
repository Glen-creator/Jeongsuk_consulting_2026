# 조로 컨설팅 정석 현황판

학생 200명+ 컨설팅 데이터를 로컬에서 영구적으로 관리하는 단일 사용자 웹 앱.

## 현재 진행 상태

| Phase | 내용 | 상태 |
|---|---|---|
| 0 | 폴더 구조, Flask, SQLite 9개 테이블, 홈 대시보드 | ✅ 완료 |
| 1 | 학생 등록/조회/검색/상세(프로필 탭) | ✅ 완료 |
| 2 | 경험 카드 / 마스터 자소서 / 지원 기업 | ⏳ 다음 단계 |
| 3 | 세션 로그 (상담·모의면접 통합) / 태스크 | ⏳ |
| 4 | AI 통합 (Claude API): 자소서 초안 / JD 분석 / 면접질문 | ⏳ |
| 5 | 파일 임포트 (Word/PDF/Notion) / 학생 리포트 PDF | ⏳ |
| 6 | 통계 대시보드 / FTS5 검색 / UI 다듬기 | ⏳ |

## 빠른 시작 (3분)

### 1. 폴더 옮기기
지금 `outputs/joro/` 안에 있는 폴더를 본인이 원하는 위치로 옮기세요. 예:
```
~/Documents/joro
```

### 2. Python 가상환경 + 의존성 설치
```bash
cd ~/Documents/joro
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. 환경변수 설정
```bash
cp .env.example .env
# .env 열어서 ANTHROPIC_API_KEY 채우기 (지금은 비워둬도 동작함, AI 기능만 비활성)
```

### 4. 실행
```bash
python app.py
```
→ http://localhost:5500 접속

### 5. 테스트 데이터 (선택)
```bash
python scripts/seed_test_student.py
```
"테스트학생" 1명 + 일정 + 태스크 + 지원 레코드 + 마스터 자소서까지 시드.

### 6. 부팅시 자동 실행 (Mac)
```bash
bash scripts/install_launchd.sh
```
이제 Mac을 재부팅해도 자동으로 서버가 켜집니다.
**크롬에서 http://localhost:5500 접속 → ⌘D로 즐겨찾기 추가**

해제는 `bash scripts/uninstall_launchd.sh`

### 7. 매일 새벽 자동 백업 (선택)
```bash
bash scripts/install_backup_cron.sh
```
매일 03:00에 `backups/auto_YYYY-MM-DD.db`로 복사. 30일 보관.

수동 백업은 홈 대시보드의 **💾 지금 백업** 버튼.

### 8. GitHub 연동 (선택)
GitHub 레포: https://github.com/Glen-creator/Jeongsuk_consulting_2026

```bash
bash scripts/setup_git.sh   # git init + 첫 커밋 + 원격 등록
git push -u origin main     # 첫 push (인증 필요)
```

**인증 방법** (둘 중 하나)
- **Personal Access Token (간편)**: https://github.com/settings/tokens → Fine-grained tokens 발급 → 비밀번호 자리에 token 입력
- **SSH 키 (영구적)**: `ssh-keygen -t ed25519 -C "hello.i.am.hoonki@gmail.com"` → `cat ~/.ssh/id_ed25519.pub` 내용을 GitHub Settings → SSH keys에 추가 → `git remote set-url origin git@github.com:Glen-creator/Jeongsuk_consulting_2026.git`

이후 변경사항은 평소대로:
```bash
git add .
git commit -m "변경 내용"
git push
```

**⚠️ 주의**: `.env` 파일에는 Claude API 키가 들어가니까 **절대 커밋되면 안 됩니다**. .gitignore에 이미 등록돼 있지만, 혹시 실수로 push했다면 즉시 [API 키를 회전](https://console.anthropic.com/settings/keys)하세요.

## 폴더 구조
```
joro/
├── app.py                  # Flask 앱 (라우팅 전체)
├── config.py               # 설정 (.env 로드)
├── db.py                   # SQLite 헬퍼
├── schema.sql              # DB 스키마 (9개 테이블)
├── requirements.txt
├── .env.example            # 환경변수 템플릿
├── README.md               # 이 파일
├── joro.db                 # ⬅︎ 첫 실행 시 자동 생성 (모든 데이터)
├── templates/              # Jinja2 HTML
│   ├── base.html
│   ├── home.html
│   ├── students_list.html
│   ├── students_new.html
│   ├── students_detail.html
│   ├── ai_tools.html
│   └── _form_macros.html
├── scripts/
│   ├── install_launchd.sh       # 부팅시 자동 시작
│   ├── uninstall_launchd.sh
│   ├── install_backup_cron.sh   # 매일 자동 백업
│   ├── backup.py                # 백업 로직
│   └── seed_test_student.py     # 테스트 데이터
├── backups/                # 자동 생성됨
└── logs/                   # 자동 생성됨 (launchd 로그)
```

## DB 테이블 (9개)
1. `students` — 학생 마스터 (29개 필드 + extra_json)
2. `experiences` — STAR 구조 경험 카드 (AI 추천의 재료)
3. `master_essays` — 문항 카테고리별 마스터 자소서
4. `applications` — 기업별 지원 레코드 (서류/인적성/면접/최종 상태)
5. `application_essays` — 지원별 자소서 (마스터에서 가지치기)
6. `sessions` — 상담/모의면접/자소서첨삭 통합 세션
7. `interview_logs` — 세션 자식 (예상질문·답변·피드백)
8. `tasks` — 내부 태스크
9. `ai_call_log` — Claude API 호출 이력 (비용 추적)

## 트러블슈팅

**포트 5500이 다른 앱과 충돌**
→ `.env`에서 `PORT=5501` 등으로 변경

**자동 시작이 안 됨**
→ `tail -f logs/stderr.log`로 로그 확인. Python 경로 문제일 가능성 높음. `.venv` 만들고 다시 install.

**DB 깨짐 / 잘못 등록**
→ `backups/` 폴더의 가장 최근 `.db`를 `joro.db`로 복사하면 복원

**Tailwind가 안 보임**
→ 인터넷 연결 확인 (CDN 사용 중). 오프라인 사용이 필요하면 추후 로컬 빌드로 변경 가능.

## 다음 단계 (Phase 2~)
- 학생 상세 페이지의 "경험" / "마스터 자소서" / "지원 기업" 탭 활성화
- AI 도구 탭에서 Claude API 호출
- Word/PDF/Notion 파일 → 자동 필드 매핑
