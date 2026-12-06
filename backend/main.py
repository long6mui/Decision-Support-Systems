# -*- coding: utf-8 -*-
"""
Backend Server cho Hệ Trợ Giúp Quyết Định HUST CareerDSS v2.0:
- Phục vụ REST API (/api/bootstrap, /api/students, /api/ahp/calculate, /api/dss/recommend, /api/dss/what-if, /api/jobs, /api/sessions)
- Lưu mới và cập nhật hồ sơ sinh viên + kỹ năng đã tích trong cùng một giao dịch (transaction) SQLite
- Phục vụ trực tiếp giao diện Web tại http://127.0.0.1:8000
"""

from __future__ import annotations

import json
import os
import re
import sys
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import parse_qs, urlparse

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.database.seed_data import DB_PATH, init_database
from backend.services.dss_engine import (
    AHP_PRESETS,
    REJECTION_REASON_LABELS,
    calculate_ahp,
    get_db_connection,
    load_catalog_maps,
    run_dss_pipeline,
    run_what_if_simulation,
)


def ensure_db_ready():
    if not DB_PATH.exists():
        init_database(preserve_history=True)
        return
    # Kiểm tra xem CSDL đã có bảng offices của v2.0 chưa; nếu chưa thì nâng cấp giữ lịch sử
    conn = get_db_connection(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='offices'")
    has_v2 = cur.fetchone() is not None
    conn.close()
    if not has_v2:
        init_database(preserve_history=True)


def fetch_students_from_db(conn, student_id: Optional[int] = None) -> List[Dict[str, Any]]:
    cur = conn.cursor()
    where_clause = "WHERE sp.id = ?" if student_id is not None else ""
    params = (int(student_id),) if student_id is not None else ()
    cur.execute(
        f"""
        SELECT
            sp.*,
            m.name AS major_name,
            m.school_faculty,
            m.domain_group,
            w.name AS ward_name,
            w.unit_type AS ward_unit_type,
            p.name AS province_name
        FROM student_profiles sp
        JOIN majors m ON sp.major_code = m.code
        JOIN wards w ON sp.ward_code = w.code
        JOIN provinces p ON sp.province_code = p.code
        {where_clause}
        ORDER BY sp.is_sample DESC, sp.id ASC
        """,
        params,
    )
    students = [dict(r) for r in cur.fetchall()]
    if not students:
        return []

    cur.execute(
        """
        SELECT ss.student_id, ss.skill_id, s.name AS skill_name, s.category
        FROM student_skills ss
        JOIN skills s ON ss.skill_id = s.id
        ORDER BY ss.skill_id ASC
        """
    )
    skills_by_stu: Dict[int, List[Dict[str, Any]]] = {}
    skill_ids_by_stu: Dict[int, List[int]] = {}
    for r in cur.fetchall():
        d = dict(r)
        sid = int(d["student_id"])
        skills_by_stu.setdefault(sid, []).append(d)
        skill_ids_by_stu.setdefault(sid, []).append(int(d["skill_id"]))

    for st in students:
        sid = int(st["id"])
        st["skills"] = skills_by_stu.get(sid, [])
        st["skill_ids"] = skill_ids_by_stu.get(sid, [])
        try:
            st["preferred_levels"] = json.loads(st.get("preferred_levels_json") or '["Intern","Fresher","Junior","Management Trainee"]')
        except Exception:
            st["preferred_levels"] = ["Intern", "Fresher", "Junior", "Management Trainee"]
        street = (st.get("street_address") or "").strip()
        st["full_address"] = (
            f"{street}, {st['ward_name']}, {st['province_name']}"
            if street
            else f"{st['ward_name']}, {st['province_name']}"
        )

    return students


def create_or_update_student(payload: Dict[str, Any], student_id: Optional[int] = None) -> Dict[str, Any]:
    """
    Tạo mới (POST /api/students) hoặc cập nhật (PUT /api/students/<id>) hồ sơ sinh viên
    và các kỹ năng đã tích trong cùng một giao dịch (transaction) SQLite.
    """
    ensure_db_ready()
    full_name = str(payload.get("full_name") or "").strip()
    if not full_name:
        raise ValueError("Họ tên sinh viên không được để trống.")

    student_code = str(payload.get("student_code") or "").strip() or None
    major_code = str(payload.get("major_code") or "IT1").strip()
    gpa = float(payload.get("gpa", 3.0))
    if gpa < 0.0 or gpa > 4.0:
        raise ValueError("GPA phải nằm trong khoảng 0.0 đến 4.0.")

    english_tier = int(payload.get("english_tier", 3))
    if english_tier < 1 or english_tier > 6:
        raise ValueError("Bậc ngoại ngữ phải từ 1 đến 6.")

    english_cert = str(payload.get("english_cert") or "").strip() or None
    internship_months = max(0, int(payload.get("internship_months", 0)))
    ward_code = str(payload.get("ward_code") or "HN_KIM_LIEN").strip()
    street_address = str(payload.get("street_address") or "").strip() or None
    min_expected_salary = max(0.0, float(payload.get("min_expected_salary", 10.0)))
    max_radius_km = min(50.0, max(0.5, float(payload.get("max_radius_km", 25.0))))
    preferred_work_mode = str(payload.get("preferred_work_mode") or "Any")
    if preferred_work_mode not in ("Any", "Onsite", "Hybrid", "Remote"):
        preferred_work_mode = "Any"

    levels = payload.get("preferred_levels") or ["Intern", "Fresher", "Junior", "Management Trainee"]
    preferred_levels_json = json.dumps(levels, ensure_ascii=False)
    career_goal = str(payload.get("career_goal") or "").strip() or None
    persona_preset = str(payload.get("persona_preset") or "default_40_30_20_10")

    raw_skill_ids = payload.get("skill_ids", [])
    skill_ids = sorted({int(x) for x in raw_skill_ids})

    conn = get_db_connection(DB_PATH)
    try:
        cur = conn.cursor()
        # Lấy đúng province_code từ ward_code để đảm bảo nhất quán địa giới 2 cấp
        cur.execute("SELECT province_code FROM wards WHERE code = ?", (ward_code,))
        w_row = cur.fetchone()
        if not w_row:
            raise ValueError(f"Mã xã/phường không hợp lệ: {ward_code}")
        province_code = str(w_row["province_code"])

        cur.execute("SELECT code FROM majors WHERE code = ?", (major_code,))
        if not cur.fetchone():
            raise ValueError(f"Mã chương trình đào tạo không hợp lệ: {major_code}")

        with conn:  # Giao dịch nguyên tử (Atomic SQLite Transaction)
            if student_id is None:
                cur.execute(
                    """
                    INSERT INTO student_profiles (
                        student_code, full_name, is_sample, major_code, gpa,
                        english_tier, english_cert, internship_months,
                        province_code, ward_code, street_address,
                        min_expected_salary, max_radius_km, preferred_work_mode,
                        preferred_levels_json, career_goal, persona_preset, updated_at
                    ) VALUES (?, ?, 0, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now', 'localtime'))
                    """,
                    (
                        student_code,
                        full_name,
                        major_code,
                        gpa,
                        english_tier,
                        english_cert,
                        internship_months,
                        province_code,
                        ward_code,
                        street_address,
                        min_expected_salary,
                        max_radius_km,
                        preferred_work_mode,
                        preferred_levels_json,
                        career_goal,
                        persona_preset,
                    ),
                )
                target_id = int(cur.lastrowid)
            else:
                target_id = int(student_id)
                cur.execute("SELECT id FROM student_profiles WHERE id = ?", (target_id,))
                if not cur.fetchone():
                    raise ValueError(f"Không tìm thấy hồ sơ sinh viên ID = {target_id}")
                cur.execute(
                    """
                    UPDATE student_profiles
                    SET student_code = ?, full_name = ?, major_code = ?, gpa = ?,
                        english_tier = ?, english_cert = ?, internship_months = ?,
                        province_code = ?, ward_code = ?, street_address = ?,
                        min_expected_salary = ?, max_radius_km = ?, preferred_work_mode = ?,
                        preferred_levels_json = ?, career_goal = ?, persona_preset = ?,
                        updated_at = datetime('now', 'localtime')
                    WHERE id = ?
                    """,
                    (
                        student_code,
                        full_name,
                        major_code,
                        gpa,
                        english_tier,
                        english_cert,
                        internship_months,
                        province_code,
                        ward_code,
                        street_address,
                        min_expected_salary,
                        max_radius_km,
                        preferred_work_mode,
                        preferred_levels_json,
                        career_goal,
                        persona_preset,
                        target_id,
                    ),
                )
                cur.execute("DELETE FROM student_skills WHERE student_id = ?", (target_id,))

            if skill_ids:
                cur.executemany(
                    "INSERT INTO student_skills (student_id, skill_id) VALUES (?, ?)",
                    [(target_id, sid) for sid in skill_ids],
                )

        saved_list = fetch_students_from_db(conn, target_id)
        return saved_list[0]
    finally:
        conn.close()


def get_bootstrap_data() -> Dict[str, Any]:
    """Lấy toàn bộ danh mục khởi tạo cho Giao diện HUST CareerDSS v2.0."""
    ensure_db_ready()
    conn = get_db_connection(DB_PATH)
    cur = conn.cursor()

    cur.execute("SELECT * FROM provinces ORDER BY is_major_hub DESC, name ASC")
    provinces = [dict(r) for r in cur.fetchall()]

    cur.execute("SELECT * FROM wards ORDER BY province_code ASC, is_urban_core DESC, name ASC")
    wards = [dict(r) for r in cur.fetchall()]

    cur.execute(
        """
        SELECT la.*, w.name AS ward_name, p.name AS province_name
        FROM legacy_address_aliases la
        JOIN wards w ON la.ward_code = w.code
        JOIN provinces p ON la.province_code = p.code
        ORDER BY la.id ASC
        """
    )
    legacy_aliases = [dict(r) for r in cur.fetchall()]

    cur.execute("SELECT * FROM majors ORDER BY rowid ASC")
    majors = [dict(r) for r in cur.fetchall()]

    cur.execute("SELECT * FROM skills ORDER BY id ASC")
    skills = [dict(r) for r in cur.fetchall()]

    cur.execute("SELECT * FROM companies ORDER BY rating DESC, id ASC")
    companies = [dict(r) for r in cur.fetchall()]

    cur.execute(
        """
        SELECT o.*, c.short_name AS company_short, w.name AS ward_name, p.code AS province_code, p.name AS province_name
        FROM offices o
        JOIN companies c ON o.company_id = c.id
        JOIN wards w ON o.ward_code = w.code
        JOIN provinces p ON w.province_code = p.code
        ORDER BY o.office_code ASC
        """
    )
    offices = [dict(r) for r in cur.fetchall()]

    cur.execute("SELECT * FROM criteria ORDER BY sort_order ASC")
    criteria = [dict(r) for r in cur.fetchall()]

    students = fetch_students_from_db(conn)

    cur.execute("SELECT COUNT(*) AS cnt, AVG(salary_min) AS avg_min, AVG(salary_max) AS avg_max FROM jobs")
    job_stat = dict(cur.fetchone())

    conn.close()

    return {
        "model_version": "v2_4criteria",
        "provinces": provinces,
        "wards": wards,
        "legacy_address_aliases": legacy_aliases,
        "majors": majors,
        "skills": skills,
        "companies": companies,
        "offices": offices,
        "criteria": criteria,
        "student_profiles": students,
        "ahp_presets": AHP_PRESETS,
        "rejection_reason_labels": REJECTION_REASON_LABELS,
        "market_stats": {
            "total_jobs": job_stat["cnt"],
            "total_companies": len(companies),
            "total_offices": len(offices),
            "total_skills": len(skills),
            "total_majors": len(majors),
            "total_provinces": len(provinces),
            "total_wards": len(wards),
            "avg_salary_min": round(float(job_stat["avg_min"] or 0), 1),
            "avg_salary_max": round(float(job_stat["avg_max"] or 0), 1),
        },
    }


def save_dss_session(result: Dict[str, Any]) -> int:
    conn = get_db_connection(DB_PATH)
    cur = conn.cursor()
    student = result.get("student", {})
    ahp = result.get("ahp", {})

    stu_id = student.get("id")
    if stu_id is not None:
        cur.execute("SELECT id FROM student_profiles WHERE id = ?", (int(stu_id),))
        if not cur.fetchone():
            stu_id = None

    top5_summary = [
        {
            "rank": j["topsis"]["rank"],
            "job_code": j["job_code"],
            "title": j["title"],
            "company": j["company_short"],
            "office": j["office_name"],
            "c_star": j["topsis"]["c_star"],
        }
        for j in result.get("ranked_jobs", [])[:5]
    ]
    cur.execute(
        """
        INSERT INTO dss_sessions (
            student_id, student_name, model_version, ahp_matrix_json, weights_json,
            lambda_max, consistency_index, consistency_ratio, top_results_json
        ) VALUES (?, ?, 'v2_4criteria', ?, ?, ?, ?, ?, ?)
        """,
        (
            stu_id,
            student.get("full_name", "Sinh viên"),
            json.dumps(ahp.get("pairwise_matrix", [])),
            json.dumps(ahp.get("weights_display", ahp.get("weights", []))),
            float(ahp.get("lambda_max", 4.0)),
            float(ahp.get("ci", 0.0)),
            float(ahp.get("cr", 0.0)),
            json.dumps(top5_summary, ensure_ascii=False),
        ),
    )
    session_id = int(cur.lastrowid)
    conn.commit()
    conn.close()
    return session_id


def list_jobs_catalog(query_params: Dict[str, list]) -> Dict[str, Any]:
    ensure_db_ready()
    conn = get_db_connection(DB_PATH)
    jobs, _dist_map, _wards_map, _majors_map = load_catalog_maps(conn)
    conn.close()

    job_field = (query_params.get("job_field") or [None])[0]
    level = (query_params.get("level") or [None])[0]
    q = ((query_params.get("q") or [""])[0]).strip().lower()

    filtered = []
    for j in jobs:
        if job_field and job_field != "ALL" and j["job_field"] != job_field:
            continue
        if level and level != "ALL" and j["level"] != level:
            continue
        if q and (q not in j["title"].lower() and q not in j["company_name"].lower()):
            continue
        filtered.append(j)

    return {"total": len(filtered), "jobs": filtered}


def get_recent_sessions() -> Dict[str, Any]:
    ensure_db_ready()
    conn = get_db_connection(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT * FROM dss_sessions ORDER BY id DESC LIMIT 20")
    rows = []
    for r in cur.fetchall():
        d = dict(r)
        d["weights"] = json.loads(d["weights_json"])
        d["top_results"] = json.loads(d["top_results_json"])
        rows.append(d)
    conn.close()
    return {"sessions": rows}


class DSSRequestHandler(BaseHTTPRequestHandler):
    def _send_json(self, status_code: int, data: Any):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        query_params = parse_qs(parsed.query)

        try:
            if path == "/api/health":
                self._send_json(200, {"status": "ok", "service": "HUST CareerDSS v2.0", "model_version": "v2_4criteria"})
            elif path == "/api/bootstrap":
                self._send_json(200, get_bootstrap_data())
            elif path == "/api/students":
                ensure_db_ready()
                conn = get_db_connection(DB_PATH)
                students = fetch_students_from_db(conn)
                conn.close()
                self._send_json(200, {"students": students})
            elif re.match(r"^/api/students/\d+$", path):
                stu_id = int(path.split("/")[-1])
                ensure_db_ready()
                conn = get_db_connection(DB_PATH)
                students = fetch_students_from_db(conn, stu_id)
                conn.close()
                if not students:
                    self._send_json(404, {"error": f"Không tìm thấy hồ sơ ID={stu_id}"})
                else:
                    self._send_json(200, {"student": students[0]})
            elif path == "/api/jobs":
                self._send_json(200, list_jobs_catalog(query_params))
            elif path == "/api/sessions":
                self._send_json(200, get_recent_sessions())
            elif path in ("/", "/index.html") or path.startswith("/src/"):
                rel_path = "index.html" if path in ("/", "/index.html") else path.lstrip("/")
                file_path = (ROOT_DIR / "frontend" / rel_path).resolve()
                frontend_root = (ROOT_DIR / "frontend").resolve()
                if str(file_path).startswith(str(frontend_root)) and file_path.is_file():
                    ext = file_path.suffix.lower()
                    mime_map = {
                        ".html": "text/html; charset=utf-8",
                        ".css": "text/css; charset=utf-8",
                        ".js": "application/javascript; charset=utf-8",
                        ".json": "application/json; charset=utf-8",
                    }
                    body = file_path.read_bytes()
                    self.send_response(200)
                    self.send_header("Content-Type", mime_map.get(ext, "application/octet-stream"))
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                else:
                    self._send_json(404, {"error": f"Không tìm thấy tệp giao diện: {path}"})
            else:
                self._send_json(404, {"error": f"Endpoint không tồn tại: {path}"})
        except Exception as exc:
            traceback.print_exc()
            self._send_json(500, {"error": str(exc)})

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        content_len = int(self.headers.get("Content-Length", 0))
        raw_body = self.rfile.read(content_len).decode("utf-8") if content_len > 0 else "{}"

        try:
            payload = json.loads(raw_body) if raw_body else {}
            if path == "/api/students":
                saved = create_or_update_student(payload, student_id=None)
                self._send_json(201, {"student": saved})
            elif path == "/api/ahp/calculate":
                matrix = payload.get("ahp_matrix") or AHP_PRESETS["default_40_30_20_10"]["matrix"]
                codes = payload.get("criteria_codes")
                self._send_json(200, calculate_ahp(matrix, codes))
            elif path == "/api/dss/recommend":
                ensure_db_ready()
                res = run_dss_pipeline(payload, db_path=DB_PATH)
                session_id = save_dss_session(res)
                res["session_id"] = session_id
                self._send_json(200, res)
            elif path == "/api/dss/what-if":
                ensure_db_ready()
                res = run_what_if_simulation(payload, db_path=DB_PATH)
                self._send_json(200, res)
            else:
                self._send_json(404, {"error": f"Endpoint POST không tồn tại: {path}"})
        except Exception as exc:
            traceback.print_exc()
            self._send_json(400, {"error": str(exc)})

    def do_PUT(self):
        parsed = urlparse(self.path)
        path = parsed.path
        content_len = int(self.headers.get("Content-Length", 0))
        raw_body = self.rfile.read(content_len).decode("utf-8") if content_len > 0 else "{}"

        try:
            payload = json.loads(raw_body) if raw_body else {}
            if re.match(r"^/api/students/\d+$", path):
                stu_id = int(path.split("/")[-1])
                saved = create_or_update_student(payload, student_id=stu_id)
                self._send_json(200, {"student": saved})
            else:
                self._send_json(404, {"error": f"Endpoint PUT không tồn tại: {path}"})
        except Exception as exc:
            traceback.print_exc()
            self._send_json(400, {"error": str(exc)})


def run_server(host: str = "127.0.0.1", port: int = 8000):
    ensure_db_ready()
    server = ThreadingHTTPServer((host, port), DSSRequestHandler)
    print(f"=== HUST CareerDSS v2.0 Backend đang chạy tại http://{host}:{port} ===")
    server.serve_forever()


if __name__ == "__main__":
    port_num = int(os.environ.get("PORT", "8000"))
    run_server(host="127.0.0.1", port=port_num)
