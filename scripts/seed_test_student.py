"""테스트 학생 1명 + 일정 1건 + 태스크 2건 시드.

사용: python scripts/seed_test_student.py
"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from db import standalone_conn, init_db


def seed():
    init_db()
    with standalone_conn() as conn:
        # 이미 테스트 학생 있으면 스킵
        existing = conn.execute("SELECT id FROM students WHERE name = '테스트학생'").fetchone()
        if existing:
            print(f"이미 테스트 학생이 있습니다 (id={existing['id']})")
            return existing["id"]

        cur = conn.execute(
            """
            INSERT INTO students (
                cohort, first_impression, interview_prep_status,
                primary_role, secondary_role, interviewer,
                issue_flag, issue_note, note,
                name, phone, age, residence,
                school, major, double_major, student_id, gpa, graduation,
                english, second_language, certificates,
                target_role, career_internship, job_change_reason,
                activities, other, application_history, qa
            ) VALUES (
                '11기', '밝고 단정함, 목소리 좋음', '진행중',
                '데이터분석', '경영기획', '글렌',
                0, NULL, '컴공+경영 복수전공으로 데이터+비즈니스 둘 다 가능',
                '테스트학생', '010-1234-5678', 25, '서울 마포',
                '연세대학교', '컴퓨터공학', '경영학', '202012345', '3.85/4.5', '2026.02',
                '토익 920, 오픽 IH', '일본어 JLPT N2', '정보처리기사, ADsP',
                '데이터분석가, 비즈니스 애널리스트', '카카오 데이터팀 인턴 6개월 (없음)', NULL,
                '데이터 학회 부회장 1년', '깃허브 활발', '지난 시즌 네이버·카카오·라인 서류탈락', '비전공자 동아리 운영 경험 강조 가능'
            )
            """
        )
        student_id = cur.lastrowid
        print(f"✅ 테스트 학생 생성 (id={student_id})")

        # 경험 카드 1개
        conn.execute(
            """
            INSERT INTO experiences (student_id, title, period, role, situation, task, action, result, keywords, raw_summary)
            VALUES (?, '카카오 데이터팀 인턴', '2024.07~2024.12', '데이터 분석 인턴',
                    '신규 알림 기능 도입 후 사용자 이탈률이 12% 증가',
                    '이탈 원인 분석 및 개선안 제시',
                    'SQL로 푸시 발송 시점·빈도와 이탈 상관관계 분석, A/B 테스트 설계 제안',
                    '발송 시간 변경으로 이탈률 7%p 감소, 분기 OKR 달성',
                    '데이터분석, SQL, A/B테스트, 비즈니스 인사이트',
                    '카카오 톡채널 이탈 분석 프로젝트')
            """,
            (student_id,),
        )
        print("✅ 경험 카드 1개 추가")

        # 일정 (오늘)
        from datetime import datetime, timedelta
        today_2pm = datetime.now().replace(hour=14, minute=0, second=0, microsecond=0).strftime("%Y-%m-%d %H:%M:%S")
        conn.execute(
            """
            INSERT INTO sessions (student_id, session_type, scheduled_at, location, topic, status)
            VALUES (?, '상담', ?, '강남 스터디카페', '자소서 방향 잡기', '예정')
            """,
            (student_id, today_2pm),
        )
        print("✅ 오늘 14:00 상담 일정 추가")

        # 태스크
        deadline = (datetime.now() + timedelta(days=2)).strftime("%Y-%m-%d")
        conn.execute(
            """INSERT INTO tasks (student_id, title, deadline, priority) VALUES (?, ?, ?, '높음')""",
            (student_id, '테스트학생 자소서 1차 첨삭', deadline),
        )
        conn.execute(
            """INSERT INTO tasks (student_id, title, priority) VALUES (?, ?, '중간')""",
            (student_id, '테스트학생 카카오 JD 분석'),
        )
        print("✅ 태스크 2개 추가")

        # 지원 레코드
        deadline_a = (datetime.now() + timedelta(days=4)).strftime("%Y-%m-%d")
        conn.execute(
            """
            INSERT INTO applications (student_id, company, position, industry, jd_text, applied_date, deadline, document_status, final_status)
            VALUES (?, '카카오', '데이터 애널리스트', 'IT',
                    '톡채널 데이터 분석 / SQL 필수 / A/B 테스트 경험 우대',
                    NULL, ?, '미제출', '대기')
            """,
            (student_id, deadline_a),
        )
        print("✅ 카카오 지원 레코드 추가 (마감 4일 후)")

        # 마스터 자소서
        conn.execute(
            """
            INSERT INTO master_essays (student_id, category, question_text, answer_text, char_count, version)
            VALUES (?, '성장과정', '본인의 성장과정을 서술하시오 (700자)',
                    '어렸을 때부터 호기심이 많아 새로운 것을 시도하는 데 주저함이 없었습니다...',
                    35, 1)
            """,
            (student_id,),
        )
        print("✅ 마스터 자소서 (성장과정) 1건 추가")

        return student_id


if __name__ == "__main__":
    sid = seed()
    print(f"\n🎉 시드 완료! 접속: http://localhost:5500/students/{sid}")
