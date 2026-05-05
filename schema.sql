-- 조로 컨설팅 정석 현황판 — SQLite 스키마
-- 모든 시간은 ISO8601 텍스트로 저장 (datetime('now', 'localtime'))

PRAGMA foreign_keys = ON;
PRAGMA journal_mode = WAL;

-- 1. 학생 마스터
CREATE TABLE IF NOT EXISTS students (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    -- 컨설팅 메타
    cohort          TEXT,                       -- 기수 (예: "11기")
    first_impression TEXT,                       -- 첫인상 메모
    interview_prep_status TEXT,                  -- 면접대비 상태 (필요/진행중/완료)
    primary_role    TEXT,                       -- 주직무
    secondary_role  TEXT,                       -- 부직무
    interviewer     TEXT,                       -- 인터뷰어 (담당 컨설턴트)
    issue_flag      INTEGER DEFAULT 0,          -- 이슈 있음 (0/1)
    issue_note      TEXT,                       -- 이슈 내용
    note            TEXT,                       -- 비고
    -- 식별
    name            TEXT NOT NULL,
    phone           TEXT,
    age             INTEGER,
    residence       TEXT,                       -- 사는 곳
    -- 학업
    school          TEXT,
    major           TEXT,
    double_major    TEXT,                       -- 복수전공
    student_id      TEXT,                       -- 학번
    gpa             TEXT,                       -- "3.85/4.5"
    graduation      TEXT,                       -- 졸업예정
    -- 어학·자격증
    english         TEXT,                       -- 영어 점수 (토익/오픽 등)
    second_language TEXT,                       -- 제2외국어
    certificates    TEXT,                       -- 자격증
    -- 지원
    target_role     TEXT,                       -- 지원직무
    career_internship TEXT,                     -- 경력과 인턴 (연봉)
    job_change_reason TEXT,                     -- 이직사유
    activities      TEXT,                       -- 대외활동
    other           TEXT,                       -- 그밖에
    application_history TEXT,                   -- 지원경험
    qa              TEXT,                       -- 질의응답 (자유 메모)
    -- 확장 (추후 필드 추가용)
    extra_json      TEXT,                       -- JSON 문자열
    -- 시스템
    created_at      TEXT DEFAULT (datetime('now', 'localtime')),
    updated_at      TEXT DEFAULT (datetime('now', 'localtime'))
);
CREATE INDEX IF NOT EXISTS idx_students_name ON students(name);
CREATE INDEX IF NOT EXISTS idx_students_cohort ON students(cohort);
CREATE INDEX IF NOT EXISTS idx_students_issue ON students(issue_flag);

-- 2. 경험 카드 (AI 추천의 핵심 재료)
CREATE TABLE IF NOT EXISTS experiences (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id      INTEGER NOT NULL,
    title           TEXT NOT NULL,              -- 제목
    period          TEXT,                       -- "2024.01~2024.06"
    role            TEXT,                       -- 역할
    situation       TEXT,                       -- S
    task            TEXT,                       -- T
    action          TEXT,                       -- A
    result          TEXT,                       -- R
    keywords        TEXT,                       -- "데이터분석, 협업, 자동화" (콤마 분리)
    raw_summary     TEXT,                       -- 원본 요약 (자유)
    created_at      TEXT DEFAULT (datetime('now', 'localtime')),
    updated_at      TEXT DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_experiences_student ON experiences(student_id);

-- 3. 마스터 자소서 (문항 카테고리별)
CREATE TABLE IF NOT EXISTS master_essays (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id      INTEGER NOT NULL,
    category        TEXT NOT NULL,              -- 성장과정/지원동기/입사후포부/강점약점/협업경험/기타
    question_text   TEXT,                       -- 문항 원문
    answer_text     TEXT,                       -- 답변 본문 (마크다운)
    char_count      INTEGER DEFAULT 0,          -- 글자수
    version         INTEGER DEFAULT 1,
    used_in         TEXT,                       -- 활용한 기업 (콤마 분리)
    rating          INTEGER DEFAULT 0,          -- 0~5
    created_at      TEXT DEFAULT (datetime('now', 'localtime')),
    updated_at      TEXT DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_master_essays_student ON master_essays(student_id);
CREATE INDEX IF NOT EXISTS idx_master_essays_category ON master_essays(category);

-- 4. 기업별 지원 레코드
CREATE TABLE IF NOT EXISTS applications (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id      INTEGER NOT NULL,
    company         TEXT NOT NULL,
    position        TEXT,                       -- 직무
    industry        TEXT,                       -- 산업
    jd_text         TEXT,                       -- JD 원문
    applied_date    TEXT,                       -- 지원일
    deadline        TEXT,                       -- 마감일 (대시보드 알림용)
    document_status TEXT DEFAULT '미제출',       -- 서류
    aptitude_status TEXT DEFAULT '해당없음',     -- 인적성
    interview_status TEXT DEFAULT '해당없음',    -- 면접
    final_status    TEXT DEFAULT '대기',         -- 합격/탈락/대기
    result_note     TEXT,                       -- 결과 메모
    created_at      TEXT DEFAULT (datetime('now', 'localtime')),
    updated_at      TEXT DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_applications_student ON applications(student_id);
CREATE INDEX IF NOT EXISTS idx_applications_deadline ON applications(deadline);

-- 5. 지원별 자소서 (마스터에서 변형)
CREATE TABLE IF NOT EXISTS application_essays (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    application_id  INTEGER NOT NULL,
    question_text   TEXT,
    answer_text     TEXT,
    char_count      INTEGER DEFAULT 0,
    based_master_id INTEGER,                    -- 어떤 마스터 자소서에서 출발했는지
    ai_drafted      INTEGER DEFAULT 0,          -- AI 초안 사용 여부
    created_at      TEXT DEFAULT (datetime('now', 'localtime')),
    updated_at      TEXT DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (application_id) REFERENCES applications(id) ON DELETE CASCADE,
    FOREIGN KEY (based_master_id) REFERENCES master_essays(id) ON DELETE SET NULL
);
CREATE INDEX IF NOT EXISTS idx_app_essays_application ON application_essays(application_id);

-- 6. 세션 (상담 + 모의면접 + 자소서첨삭 통합)
CREATE TABLE IF NOT EXISTS sessions (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id      INTEGER NOT NULL,
    session_type    TEXT NOT NULL,              -- 상담/모의면접/자소서첨삭
    scheduled_at    TEXT,                       -- 일시
    location        TEXT,
    topic           TEXT,
    note            TEXT,                       -- 내용 메모
    next_action     TEXT,                       -- 다음 액션
    status          TEXT DEFAULT '예정',         -- 예정/완료/취소
    created_at      TEXT DEFAULT (datetime('now', 'localtime')),
    updated_at      TEXT DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_sessions_student ON sessions(student_id);
CREATE INDEX IF NOT EXISTS idx_sessions_scheduled ON sessions(scheduled_at);

-- 7. 면접 세션 상세 (세션의 자식)
CREATE TABLE IF NOT EXISTS interview_logs (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id      INTEGER NOT NULL,
    question        TEXT,                       -- 예상질문
    student_answer  TEXT,                       -- 학생 답변
    feedback        TEXT,                       -- 내 피드백
    ai_generated    INTEGER DEFAULT 0,
    created_at      TEXT DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (session_id) REFERENCES sessions(id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_interview_logs_session ON interview_logs(session_id);

-- 8. 내부 태스크
CREATE TABLE IF NOT EXISTS tasks (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id      INTEGER,                    -- nullable (학생과 무관한 태스크 가능)
    title           TEXT NOT NULL,
    deadline        TEXT,
    priority        TEXT DEFAULT '중간',         -- 높음/중간/낮음
    completed       INTEGER DEFAULT 0,
    created_at      TEXT DEFAULT (datetime('now', 'localtime')),
    updated_at      TEXT DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE SET NULL
);
CREATE INDEX IF NOT EXISTS idx_tasks_completed ON tasks(completed);
CREATE INDEX IF NOT EXISTS idx_tasks_deadline ON tasks(deadline);

-- 9. AI 호출 이력 (비용 추적)
CREATE TABLE IF NOT EXISTS ai_call_log (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id      INTEGER,
    purpose         TEXT,                       -- 자소서초안/JD분석/면접질문
    model           TEXT,
    input_tokens    INTEGER,
    output_tokens   INTEGER,
    cost_usd        REAL,
    created_at      TEXT DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE SET NULL
);
CREATE INDEX IF NOT EXISTS idx_ai_call_created ON ai_call_log(created_at);
