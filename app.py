"""조로 컨설팅 정석 현황판 — Flask 앱.

실행: python app.py
접속: http://localhost:5500
"""
from flask import Flask, render_template, request, redirect, url_for, jsonify, abort, flash
from datetime import datetime, date, timedelta
from config import Config
import db


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    app.teardown_appcontext(db.close_conn)

    # 첫 실행 시 DB 초기화
    db.init_db()

    # ─────────────────────────────────────────
    # 홈 대시보드
    # ─────────────────────────────────────────
    @app.route("/")
    def home():
        today = date.today().isoformat()
        week_later = (date.today() + timedelta(days=7)).isoformat()

        # 오늘 일정 (상담/모의면접/자소서첨삭)
        today_sessions = db.query(
            """
            SELECT s.*, st.name AS student_name
            FROM sessions s
            LEFT JOIN students st ON st.id = s.student_id
            WHERE date(s.scheduled_at) = date(?)
              AND s.status = '예정'
            ORDER BY s.scheduled_at
            """,
            (today,),
        )

        # 이번주 마감 (지원 마감일이 7일 이내)
        upcoming_deadlines = db.query(
            """
            SELECT a.*, st.name AS student_name
            FROM applications a
            LEFT JOIN students st ON st.id = a.student_id
            WHERE a.deadline IS NOT NULL
              AND date(a.deadline) BETWEEN date(?) AND date(?)
              AND a.final_status = '대기'
            ORDER BY a.deadline
            """,
            (today, week_later),
        )

        # 이슈 있는 학생
        issue_students = db.query(
            "SELECT id, name, cohort, issue_note FROM students WHERE issue_flag = 1 ORDER BY updated_at DESC LIMIT 10"
        )

        # 미완료 태스크
        open_tasks = db.query(
            """
            SELECT t.*, st.name AS student_name
            FROM tasks t
            LEFT JOIN students st ON st.id = t.student_id
            WHERE t.completed = 0
            ORDER BY
                CASE t.priority WHEN '높음' THEN 1 WHEN '중간' THEN 2 ELSE 3 END,
                COALESCE(t.deadline, '9999-12-31')
            LIMIT 15
            """
        )

        # 통계 카드
        stats = {
            "total_students": db.query_one("SELECT COUNT(*) AS c FROM students")["c"],
            "active_applications": db.query_one(
                "SELECT COUNT(*) AS c FROM applications WHERE final_status = '대기'"
            )["c"],
            "this_week_sessions": db.query_one(
                "SELECT COUNT(*) AS c FROM sessions WHERE date(scheduled_at) BETWEEN date(?) AND date(?)",
                (today, week_later),
            )["c"],
        }

        return render_template(
            "home.html",
            today_sessions=today_sessions,
            upcoming_deadlines=upcoming_deadlines,
            issue_students=issue_students,
            open_tasks=open_tasks,
            stats=stats,
        )

    # ─────────────────────────────────────────
    # 학생 CRUD
    # ─────────────────────────────────────────
    @app.route("/students")
    def students_list():
        q = request.args.get("q", "").strip()
        cohort = request.args.get("cohort", "").strip()
        issue_only = request.args.get("issue", "") == "1"

        sql = "SELECT * FROM students WHERE 1=1"
        params = []
        if q:
            sql += " AND (name LIKE ? OR phone LIKE ? OR cohort LIKE ?)"
            like = f"%{q}%"
            params.extend([like, like, like])
        if cohort:
            sql += " AND cohort = ?"
            params.append(cohort)
        if issue_only:
            sql += " AND issue_flag = 1"
        sql += " ORDER BY updated_at DESC"

        rows = db.query(sql, tuple(params))
        cohorts = [r["cohort"] for r in db.query("SELECT DISTINCT cohort FROM students WHERE cohort IS NOT NULL AND cohort != '' ORDER BY cohort DESC")]

        return render_template(
            "students_list.html",
            students=rows,
            q=q,
            cohort=cohort,
            issue_only=issue_only,
            cohorts=cohorts,
        )

    @app.route("/students/new", methods=["GET", "POST"])
    def students_new():
        if request.method == "POST":
            data = _student_from_form(request.form)
            new_id = db.execute(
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
                    :cohort, :first_impression, :interview_prep_status,
                    :primary_role, :secondary_role, :interviewer,
                    :issue_flag, :issue_note, :note,
                    :name, :phone, :age, :residence,
                    :school, :major, :double_major, :student_id, :gpa, :graduation,
                    :english, :second_language, :certificates,
                    :target_role, :career_internship, :job_change_reason,
                    :activities, :other, :application_history, :qa
                )
                """,
                data,
            )
            flash(f"학생 등록 완료: {data['name']}", "success")
            return redirect(url_for("students_detail", student_id=new_id))
        # GET — 빈 폼
        return render_template("students_new.html", student=None)

    @app.route("/students/<int:student_id>")
    def students_detail(student_id):
        s = db.query_one("SELECT * FROM students WHERE id = ?", (student_id,))
        if not s:
            abort(404)
        # 학생의 다른 데이터들 (탭에서 사용)
        experiences = db.query(
            "SELECT * FROM experiences WHERE student_id = ? ORDER BY created_at DESC",
            (student_id,),
        )
        master_essays = db.query(
            "SELECT * FROM master_essays WHERE student_id = ? ORDER BY category, version DESC",
            (student_id,),
        )
        applications = db.query(
            "SELECT * FROM applications WHERE student_id = ? ORDER BY applied_date DESC",
            (student_id,),
        )
        sessions = db.query(
            "SELECT * FROM sessions WHERE student_id = ? ORDER BY scheduled_at DESC",
            (student_id,),
        )
        return render_template(
            "students_detail.html",
            student=s,
            experiences=experiences,
            master_essays=master_essays,
            applications=applications,
            sessions=sessions,
        )

    @app.route("/students/<int:student_id>/edit", methods=["GET", "POST"])
    def students_edit(student_id):
        s = db.query_one("SELECT * FROM students WHERE id = ?", (student_id,))
        if not s:
            abort(404)
        if request.method == "POST":
            data = _student_from_form(request.form)
            data["id"] = student_id
            db.execute(
                """
                UPDATE students SET
                    cohort=:cohort, first_impression=:first_impression,
                    interview_prep_status=:interview_prep_status,
                    primary_role=:primary_role, secondary_role=:secondary_role,
                    interviewer=:interviewer,
                    issue_flag=:issue_flag, issue_note=:issue_note, note=:note,
                    name=:name, phone=:phone, age=:age, residence=:residence,
                    school=:school, major=:major, double_major=:double_major,
                    student_id=:student_id, gpa=:gpa, graduation=:graduation,
                    english=:english, second_language=:second_language,
                    certificates=:certificates,
                    target_role=:target_role, career_internship=:career_internship,
                    job_change_reason=:job_change_reason,
                    activities=:activities, other=:other,
                    application_history=:application_history, qa=:qa,
                    updated_at = datetime('now', 'localtime')
                WHERE id = :id
                """,
                data,
            )
            flash("수정 완료", "success")
            return redirect(url_for("students_detail", student_id=student_id))
        return render_template("students_new.html", student=s)

    @app.route("/students/<int:student_id>/delete", methods=["POST"])
    def students_delete(student_id):
        db.execute("DELETE FROM students WHERE id = ?", (student_id,))
        flash("학생 삭제 완료", "success")
        return redirect(url_for("students_list"))

    # ─────────────────────────────────────────
    # 검색 자동완성 (홈 검색창)
    # ─────────────────────────────────────────
    @app.route("/api/search")
    def api_search():
        q = request.args.get("q", "").strip()
        if not q:
            return jsonify([])
        rows = db.query(
            """
            SELECT id, name, cohort, school, target_role
            FROM students
            WHERE name LIKE ? OR cohort LIKE ?
            ORDER BY updated_at DESC
            LIMIT 10
            """,
            (f"%{q}%", f"%{q}%"),
        )
        return jsonify([dict(r) for r in rows])

    # ─────────────────────────────────────────
    # AI 도구 (자리만 잡고 추후 Phase 4에서 구현)
    # ─────────────────────────────────────────
    @app.route("/students/<int:student_id>/ai")
    def ai_tools(student_id):
        s = db.query_one("SELECT * FROM students WHERE id = ?", (student_id,))
        if not s:
            abort(404)
        return render_template("ai_tools.html", student=s)

    # ─────────────────────────────────────────
    # 백업 (수동)
    # ─────────────────────────────────────────
    @app.route("/admin/backup", methods=["POST"])
    def admin_backup():
        from shutil import copy2
        Config.BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        target = Config.BACKUP_DIR / f"manual_{ts}.db"
        copy2(Config.DB_PATH, target)
        flash(f"백업 완료: {target.name}", "success")
        return redirect(url_for("home"))

    # ─────────────────────────────────────────
    # 헬스체크 (launchd가 살아있는지 확인용)
    # ─────────────────────────────────────────
    @app.route("/healthz")
    def healthz():
        return {"status": "ok", "ts": datetime.now().isoformat()}

    return app


def _student_from_form(form):
    """폼 데이터를 dict로 변환. None/빈문자열 처리."""
    def s(key):
        v = form.get(key, "").strip()
        return v if v else None

    def i(key):
        v = form.get(key, "").strip()
        try:
            return int(v) if v else None
        except ValueError:
            return None

    return {
        "cohort": s("cohort"),
        "first_impression": s("first_impression"),
        "interview_prep_status": s("interview_prep_status"),
        "primary_role": s("primary_role"),
        "secondary_role": s("secondary_role"),
        "interviewer": s("interviewer"),
        "issue_flag": 1 if form.get("issue_flag") == "on" else 0,
        "issue_note": s("issue_note"),
        "note": s("note"),
        "name": form.get("name", "").strip() or "이름없음",
        "phone": s("phone"),
        "age": i("age"),
        "residence": s("residence"),
        "school": s("school"),
        "major": s("major"),
        "double_major": s("double_major"),
        "student_id": s("student_id"),
        "gpa": s("gpa"),
        "graduation": s("graduation"),
        "english": s("english"),
        "second_language": s("second_language"),
        "certificates": s("certificates"),
        "target_role": s("target_role"),
        "career_internship": s("career_internship"),
        "job_change_reason": s("job_change_reason"),
        "activities": s("activities"),
        "other": s("other"),
        "application_history": s("application_history"),
        "qa": s("qa"),
    }


if __name__ == "__main__":
    app = create_app()
    print(f"\n  🚀 조로 컨설팅 정석 현황판")
    print(f"  📍 http://localhost:{Config.PORT}\n")
    app.run(host="127.0.0.1", port=Config.PORT, debug=True)
