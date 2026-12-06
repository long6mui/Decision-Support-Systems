# -*- coding: utf-8 -*-
"""
Bộ xử lý Mô hình (Model Base Management System - MBMS) cho HUST CareerDSS v2.0:
- Hệ thống 4 tiêu chí độc lập:
    C1: Kỹ năng (BENEFIT, 0..100, tích chọn nhị phân Có/Không)
    C2: Lương (BENEFIT, triệu đồng/tháng, trung bình dải lương)
    C3: Khoảng cách (COST, km một chiều Haversine * 1.25 cho Onsite/Hybrid, 0 km cho Remote)
    C4: Hồ sơ (BENEFIT, thang 10: 0.20*NN + 0.25*KN + 0.15*GPA + 0.40*Ngành)
- Phân tích thứ bậc AHP 4x4 (RI_4 = 0.90), trọng số mặc định 40% / 30% / 20% / 10%, gợi ý chỉnh khi CR >= 0.10
- Lọc điều kiện tuyển dụng nghiêm ngặt (bán kính <= 50 km trước làm tròn, > 50 km chỉ xét Remote,
  kỹ năng bắt buộc, GPA, ngoại ngữ, kinh nghiệm, lương, hình thức, cấp độ) kèm thống kê lý do loại
- Xếp hạng TOPSIS và đối chứng SAW (đồng bộ tuyệt đối với JavaScript, bao gồm tập rỗng, 1 phương án, đồng điểm)
- Mô phỏng What-If phát hiện và gắn nhãn việc làm "Mới đủ điều kiện" (newly_eligible)
"""

from __future__ import annotations

import json
import math
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

import numpy as np

from backend.database.vn_admin_2025 import haversine_road_km

DB_DEFAULT_PATH = Path(__file__).resolve().parent.parent / "database" / "dss_job_matching.db"

# Bảng chỉ số ngẫu nhiên RI (Random Index) của Thomas L. Saaty (với n=4 -> RI = 0.90)
SAATY_RI_TABLE: Dict[int, float] = {
    1: 0.00,
    2: 0.00,
    3: 0.58,
    4: 0.90,
    5: 1.12,
    6: 1.24,
    7: 1.32,
    8: 1.41,
    9: 1.45,
    10: 1.49,
}

# Các cấu hình Ma trận So sánh Cặp AHP 4x4 theo thứ tự [C1: Kỹ năng, C2: Lương, C3: Khoảng cách, C4: Hồ sơ]
AHP_PRESETS: Dict[str, Dict[str, Any]] = {
    "default_40_30_20_10": {
        "key": "default_40_30_20_10",
        "name": "Mặc định Chuẩn (40% - 30% - 20% - 10%)",
        "description": "Trọng số chuẩn: Kỹ năng (40%), Lương (30%), Khoảng cách (20%), Hồ sơ (10%) — nhất quán tuyệt đối (CR = 0%).",
        "matrix": [
            [1.0,      4.0 / 3.0, 2.0,       4.0],
            [3.0 / 4.0, 1.0,      1.5,       3.0],
            [0.5,      2.0 / 3.0, 1.0,       2.0],
            [0.25,     1.0 / 3.0, 0.5,       1.0],
        ],
    },
    "skill_focused": {
        "key": "skill_focused",
        "name": "Ưu tiên Kỹ năng & Chuyên môn",
        "description": "Đặt trọng tâm cao nhất vào Độ đáp ứng kỹ năng (C1) và Hồ sơ đào tạo (C4) để phát triển nghề nghiệp bền vững.",
        "matrix": [
            [1.0,       2.5,       3.5,       2.0],
            [1.0 / 2.5, 1.0,       1.5,       1.0],
            [1.0 / 3.5, 1.0 / 1.5, 1.0,       0.5],
            [0.5,       1.0,       2.0,       1.0],
        ],
    },
    "income_focused": {
        "key": "income_focused",
        "name": "Ưu tiên Mức Lương & Thu nhập",
        "description": "Ưu tiên cao nhất cho Mức lương trung bình (C2) và Kỹ năng (C1), sẵn sàng di chuyển xa hơn.",
        "matrix": [
            [1.0,       0.5,       2.5,       3.0],
            [2.0,       1.0,       4.0,       5.0],
            [1.0 / 2.5, 0.25,      1.0,       1.5],
            [1.0 / 3.0, 0.2,       1.0 / 1.5, 1.0],
        ],
    },
    "near_home_focused": {
        "key": "near_home_focused",
        "name": "Ưu tiên Gần nhà / Làm Remote",
        "description": "Ưu tiên giảm thiểu Khoảng cách đi lại một chiều (C3) kết hợp đảm bảo độ khớp Kỹ năng (C1).",
        "matrix": [
            [1.0,       1.5,       0.75,      3.0],
            [1.0 / 1.5, 1.0,       0.5,       2.0],
            [4.0 / 3.0, 2.0,       1.0,       4.0],
            [1.0 / 3.0, 0.5,       0.25,      1.0],
        ],
    },
    "profile_focused": {
        "key": "profile_focused",
        "name": "Ưu tiên Lợi thế Bằng cấp & Ngoại ngữ",
        "description": "Phát huy thế mạnh điểm Hồ sơ (Ngành HUST, GPA cao, IELTS/TOEIC và Kinh nghiệm thực tập).",
        "matrix": [
            [1.0,       1.5,       2.5,       1.0],
            [1.0 / 1.5, 1.0,       2.0,       0.75],
            [1.0 / 2.5, 0.5,       1.0,       0.4],
            [1.0,       4.0 / 3.0, 2.5,       1.0],
        ],
    },
}

REJECTION_REASON_LABELS: Dict[str, str] = {
    "over_50km_not_remote": "Văn phòng cách > 50 km nhưng không phải việc Remote",
    "exceeds_user_radius": "Vượt quá bán kính di chuyển đã chọn (<= 50 km)",
    "work_mode_mismatch": "Không khớp hình thức làm việc mong muốn",
    "level_mismatch": "Không khớp cấp độ vị trí tuyển dụng",
    "below_min_salary": "Mức lương tối đa thấp hơn kỳ vọng của sinh viên",
    "missing_mandatory_skills": "Chưa tích đủ 100% kỹ năng bắt buộc của tin",
    "below_min_gpa": "GPA của sinh viên thấp hơn mức tối thiểu yêu cầu",
    "below_min_english": "Trình độ Ngoại ngữ thấp hơn bậc tối thiểu yêu cầu",
    "below_min_experience": "Số tháng Kinh nghiệm thấp hơn mức tối thiểu yêu cầu",
}


def get_db_connection(db_path: Path = DB_DEFAULT_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def rhu(val: float, digits: int = 4) -> float:
    """Làm tròn half-up đồng nhất tuyệt đối với hàm round() bên JavaScript."""
    v = float(val)
    if not math.isfinite(v):
        return 0.0
    f = 10.0 ** digits
    if v >= 0.0:
        return math.floor(v * f + 0.5 + 1e-12) / f
    return -math.floor(-v * f + 0.5 + 1e-12) / f


def calculate_ahp(matrix_input: List[List[float]], criteria_codes: Optional[List[str]] = None) -> Dict[str, Any]:
    """
    Giải mô hình AHP 4x4 của Saaty:
    - Chuẩn hóa theo cột -> Vector trọng số W
    - Tính lambda_max, CI = (lambda_max - n)/(n - 1), CR = CI / RI_n (với RI_4 = 0.90)
    - Cảnh báo và gợi ý điều chỉnh cặp tiêu chí lệch lớn nhất khi CR >= 0.10
    """
    A = np.array(matrix_input, dtype=float)
    n = A.shape[0]
    if A.shape[0] != A.shape[1]:
        raise ValueError("Ma trận so sánh cặp AHP phải là ma trận vuông.")

    if criteria_codes is None:
        criteria_codes = [f"C{i+1}" for i in range(n)]

    for i in range(n):
        A[i, i] = 1.0
        for j in range(i + 1, n):
            val = max(1.0 / 9.0, min(9.0, float(A[i, j])))
            A[i, j] = val
            A[j, i] = 1.0 / val

    col_sums = A.sum(axis=0)
    normalized_matrix = A / col_sums
    weights = normalized_matrix.mean(axis=1)
    weights = weights / weights.sum()

    weighted_sum_vector = A @ weights
    consistency_vector = weighted_sum_vector / weights
    lambda_max = float(np.mean(consistency_vector))

    ci = (lambda_max - n) / (n - 1) if n > 1 else 0.0
    ri = SAATY_RI_TABLE.get(n, 0.90)
    cr = ci / ri if ri > 0 else 0.0
    # Tránh sai số dấu phẩy động cỡ 1e-16 làm ci/cr âm rất nhỏ
    ci = max(0.0, float(ci))
    cr = max(0.0, float(cr))
    is_consistent = bool(cr < 0.10)

    inconsistency_hints = []
    for i in range(n):
        for j in range(i + 1, n):
            ideal_ratio = float(weights[i] / weights[j]) if weights[j] > 0 else 1.0
            actual_ratio = float(A[i, j])
            rel_error = abs(math.log(actual_ratio) - math.log(ideal_ratio))
            if rel_error > 0.35:
                suggested_val = round(max(1.0 / 9.0, min(9.0, ideal_ratio)), 2)
                inconsistency_hints.append({
                    "pair": f"{criteria_codes[i]} vs {criteria_codes[j]}",
                    "row_index": i,
                    "col_index": j,
                    "current_value": round(actual_ratio, 4),
                    "suggested_value": suggested_val,
                    "deviation_score": round(rel_error, 4),
                    "message": (
                        f"Cặp ({criteria_codes[i]}, {criteria_codes[j]}) đang đặt {actual_ratio:.2f}, "
                        f"nên chỉnh gần {suggested_val} (tỷ lệ trọng số {criteria_codes[i]}/{criteria_codes[j]}) để giảm CR < 0,10."
                    ),
                })

    inconsistency_hints.sort(key=lambda x: x["deviation_score"], reverse=True)

    return {
        "n": n,
        "criteria_codes": criteria_codes,
        "pairwise_matrix": np.round(A, 6).tolist(),
        "column_sums": np.round(col_sums, 6).tolist(),
        "normalized_matrix": np.round(normalized_matrix, 6).tolist(),
        "weights": [float(w) for w in weights],
        "weights_display": [round(float(w), 4) for w in weights],
        "weights_map": {criteria_codes[i]: round(float(weights[i]), 4) for i in range(n)},
        "weighted_sum_vector": np.round(weighted_sum_vector, 6).tolist(),
        "consistency_vector": np.round(consistency_vector, 6).tolist(),
        "lambda_max": round(lambda_max, 6),
        "ci": round(ci, 6),
        "ri": round(ri, 4),
        "cr": round(cr, 6),
        "is_consistent": is_consistent,
        "inconsistency_hints": inconsistency_hints[:3],
    }


def compute_major_score(student_major_code: str, student_domain_group: str, job_field: str, target_major_code: Optional[str]) -> float:
    """
    Tính điểm thành phần Ngành trên thang 10:
    - Với việc CNTT ('IT'): Nhóm CNTT HUST ('IT_HUST') = 10, Tự động hóa ('AUTOMATION') = 8, Trái ngành ('OTHER') = 4.
    - Với việc Tự động hóa ('AUTOMATION'): Nhóm Tự động hóa = 10, CNTT HUST = 8, Nhóm khác = 4.
    - Với các việc còn lại ('OTHER'): Đúng ngành (major_code == target_major_code) = 10, Khác ngành = 4.
    """
    if job_field == "IT":
        if student_domain_group == "IT_HUST":
            return 10.0
        if student_domain_group == "AUTOMATION":
            return 8.0
        return 4.0
    elif job_field == "AUTOMATION":
        if student_domain_group == "AUTOMATION":
            return 10.0
        if student_domain_group == "IT_HUST":
            return 8.0
        return 4.0
    else:
        if target_major_code and student_major_code == target_major_code:
            return 10.0
        return 4.0


def evaluate_job_for_student(
    student: Dict[str, Any],
    student_skill_ids: Set[int],
    job: Dict[str, Any],
    distance_km: float,
) -> Dict[str, Any]:
    """
    Tính chính xác giá trị 4 tiêu chí (C1, C2, C3, C4) cho cặp (Sinh viên, Việc làm):
    - C1 (Kỹ năng - BENEFIT): 100 * (tổng trọng số kỹ năng yêu cầu đã tích / tổng trọng số kỹ năng yêu cầu); không yêu cầu kỹ năng -> 100.
    - C2 (Lương - BENEFIT): (salary_min + salary_max) / 2.
    - C3 (Khoảng cách - COST): distance_km (Onsite/Hybrid) hoặc 0.0 (Remote).
    - C4 (Hồ sơ - BENEFIT): 0.20*Ngoại ngữ + 0.25*Kinh nghiệm + 0.15*GPA + 0.40*Ngành.
    """
    job_skills = job.get("required_skills", [])
    total_weight = 0.0
    earned_weight = 0.0
    mandatory_missing_count = 0

    matched_skills = []
    missing_skills = []

    for js in job_skills:
        s_id = int(js["skill_id"])
        w = float(js["weight"])
        is_mand = int(js["is_mandatory"]) == 1
        has_skill = s_id in student_skill_ids

        total_weight += w
        item_info = {
            "skill_id": s_id,
            "skill_name": js["skill_name"],
            "category": js["skill_category"],
            "weight": w,
            "is_mandatory": is_mand,
            "has_skill": has_skill,
        }
        if has_skill:
            earned_weight += w
            matched_skills.append(item_info)
        else:
            if is_mand:
                mandatory_missing_count += 1
            missing_skills.append(item_info)

    if len(job_skills) == 0 or total_weight <= 0.0:
        c1_raw = 100.0
    else:
        c1_raw = 100.0 * (earned_weight / total_weight)

    # C2: Lương trung bình (Triệu đồng/tháng)
    c2_raw = (float(job["salary_min"]) + float(job["salary_max"])) / 2.0

    # C3: Khoảng cách đi lại một chiều (km)
    c3_raw = 0.0 if job["work_mode"] == "Remote" else float(distance_km)

    # C4: Hồ sơ (0.20*NN + 0.25*KN + 0.15*GPA + 0.40*Ngành)
    stu_eng = int(student.get("english_tier", 3))
    req_eng = int(job.get("min_english_tier", 3))
    if stu_eng >= req_eng:
        eng_score = min(10.0, 8.0 + 1.0 * (stu_eng - req_eng))
    else:
        eng_score = max(2.0, 8.0 - 2.5 * (req_eng - stu_eng))

    stu_exp = int(student.get("internship_months", 0))
    req_exp = int(job.get("min_exp_months", 0))
    if stu_exp >= req_exp:
        exp_score = min(10.0, 8.0 + 0.25 * (stu_exp - req_exp))
    else:
        exp_score = max(2.0, 8.0 - 1.0 * (req_exp - stu_exp))

    stu_gpa = float(student.get("gpa", 3.0))
    req_gpa = float(job.get("min_gpa", 2.5))
    if stu_gpa >= req_gpa:
        gpa_score = min(10.0, 8.0 + 2.5 * (stu_gpa - req_gpa))
    else:
        gpa_score = max(2.0, 8.0 - 6.0 * (req_gpa - stu_gpa))

    major_score = compute_major_score(
        student_major_code=str(student.get("major_code", "IT1")),
        student_domain_group=str(student.get("domain_group", "IT_HUST")),
        job_field=str(job.get("job_field", "IT")),
        target_major_code=job.get("target_major_code"),
    )

    c4_raw = (
        0.20 * eng_score
        + 0.25 * exp_score
        + 0.15 * gpa_score
        + 0.40 * major_score
    )

    return {
        "criteria_raw": {
            "C1": c1_raw,
            "C2": c2_raw,
            "C3": c3_raw,
            "C4": c4_raw,
        },
        "criteria_values": {
            "C1": rhu(c1_raw, 2),
            "C2": rhu(c2_raw, 2),
            "C3": rhu(c3_raw, 2),
            "C4": rhu(c4_raw, 2),
        },
        "distance_info": {
            "office_distance_km_exact": distance_km,
            "office_distance_km_display": rhu(distance_km, 2),
            "commute_cost_km": rhu(c3_raw, 2),
            "is_over_50km": bool(distance_km > 50.0),
        },
        "skill_analysis": {
            "matched_count": len(matched_skills),
            "missing_count": len(missing_skills),
            "total_required": len(job_skills),
            "earned_weight": rhu(earned_weight, 2),
            "total_weight": rhu(total_weight, 2),
            "mandatory_missing_count": mandatory_missing_count,
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
        },
        "profile_breakdown": {
            "english_score": rhu(eng_score, 2),
            "experience_score": rhu(exp_score, 2),
            "gpa_score": rhu(gpa_score, 2),
            "major_score": rhu(major_score, 2),
            "formula_text": (
                f"0.20×{eng_score:.2f} + 0.25×{exp_score:.2f} + "
                f"0.15×{gpa_score:.2f} + 0.40×{major_score:.2f} = {c4_raw:.2f}"
            ),
        },
    }


def load_catalog_maps(conn: sqlite3.Connection) -> Tuple[List[Dict[str, Any]], Dict[Tuple[str, str], float], Dict[str, Dict[str, Any]], Dict[str, Dict[str, Any]]]:
    """Tải danh sách tin tuyển dụng kèm văn phòng, khoảng cách tính sẵn, thông tin xã/phường và ngành học."""
    cur = conn.cursor()
    cur.execute(
        """
        SELECT
            j.*,
            c.name AS company_name,
            c.short_name AS company_short,
            c.industry AS company_industry,
            c.size_tier AS company_size,
            c.rating AS company_rating,
            o.office_name,
            o.street_address AS office_street,
            o.ward_code AS office_ward_code,
            o.latitude AS office_lat,
            o.longitude AS office_lng,
            w.name AS office_ward_name,
            p.code AS office_province_code,
            p.name AS office_province_name
        FROM jobs j
        JOIN companies c ON j.company_id = c.id
        JOIN offices o ON j.office_code = o.office_code
        JOIN wards w ON o.ward_code = w.code
        JOIN provinces p ON w.province_code = p.code
        ORDER BY j.id ASC
        """
    )
    jobs = [dict(r) for r in cur.fetchall()]

    cur.execute(
        """
        SELECT
            js.job_id,
            js.skill_id,
            js.weight,
            js.is_mandatory,
            s.name AS skill_name,
            s.category AS skill_category
        FROM job_skills js
        JOIN skills s ON js.skill_id = s.id
        ORDER BY js.is_mandatory DESC, js.weight DESC, js.skill_id ASC
        """
    )
    skills_by_job: Dict[int, List[Dict[str, Any]]] = {}
    for row in cur.fetchall():
        d = dict(row)
        skills_by_job.setdefault(int(d["job_id"]), []).append(d)

    for j in jobs:
        j["required_skills"] = skills_by_job.get(int(j["id"]), [])
        j["full_office_address"] = f"{j['office_name']} — {j['office_street']}, {j['office_ward_name']}, {j['office_province_name']}"

    cur.execute("SELECT ward_code, office_code, distance_km FROM ward_office_distances")
    dist_map: Dict[Tuple[str, str], float] = {
        (r["ward_code"], r["office_code"]): float(r["distance_km"])
        for r in cur.fetchall()
    }

    cur.execute(
        """
        SELECT w.*, p.name AS province_name, p.is_major_hub
        FROM wards w
        JOIN provinces p ON w.province_code = p.code
        """
    )
    wards_map: Dict[str, Dict[str, Any]] = {r["code"]: dict(r) for r in cur.fetchall()}

    cur.execute("SELECT * FROM majors")
    majors_map: Dict[str, Dict[str, Any]] = {r["code"]: dict(r) for r in cur.fetchall()}

    return jobs, dist_map, wards_map, majors_map


def filter_and_evaluate_jobs(
    all_jobs: List[Dict[str, Any]],
    dist_map: Dict[Tuple[str, str], float],
    wards_map: Dict[str, Dict[str, Any]],
    student: Dict[str, Any],
    student_skill_ids: Set[int],
    constraints: Dict[str, Any],
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """
    Kiểm tra toàn bộ điều kiện lọc đầu vào (sử dụng khoảng cách thực trước khi làm tròn):
    - Bán kính người dùng chọn <= 50.0 km (bao gồm đúng 50.0 km) cho Onsite/Hybrid.
    - Văn phòng > 50.0 km: chỉ xét tin Remote (vẫn giữ số km ước tính tới văn phòng).
    - Hình thức làm việc, cấp độ, lương tối đa >= lương mong muốn.
    - Đủ 100% kỹ năng bắt buộc, đạt min_gpa, min_english_tier, min_exp_months
      (mặc định kiểm tra chặt; chỉ bỏ qua nhóm điều kiện mềm khi người dùng chủ động bật allow_soft_mismatch=True).
    - Giữ nguyên tập kết quả rỗng khi 0 tin thỏa mãn.
    """
    stu_ward_code = str(student.get("ward_code", "HN_KIM_LIEN"))
    stu_ward = wards_map.get(stu_ward_code) or next(iter(wards_map.values()))

    raw_radius = constraints.get("max_radius_km", student.get("max_radius_km", 25.0))
    max_radius_km = min(50.0, max(0.5, float(raw_radius)))
    min_salary = float(constraints.get("min_expected_salary", student.get("min_expected_salary", 0.0)))
    pref_mode = constraints.get("preferred_work_mode", student.get("preferred_work_mode", "Any"))

    levels_raw = constraints.get("levels")
    if levels_raw is None:
        if isinstance(student.get("preferred_levels_json"), str):
            try:
                levels_raw = json.loads(student["preferred_levels_json"])
            except Exception:
                levels_raw = ["Intern", "Fresher", "Junior", "Management Trainee"]
        else:
            levels_raw = ["Intern", "Fresher", "Junior", "Management Trainee"]
    allowed_levels = set(levels_raw) if levels_raw else {"Intern", "Fresher", "Junior", "Management Trainee"}

    allow_soft_mismatch = bool(constraints.get("allow_soft_mismatch", False))

    eligible_jobs: List[Dict[str, Any]] = []
    rejected_jobs_log: List[Dict[str, Any]] = []
    reason_counts: Dict[str, int] = {k: 0 for k in REJECTION_REASON_LABELS}

    stu_gpa = float(student.get("gpa", 3.0))
    stu_eng = int(student.get("english_tier", 3))
    stu_exp = int(student.get("internship_months", 0))

    for job in all_jobs:
        off_code = job["office_code"]
        if (stu_ward_code, off_code) in dist_map:
            d_km = dist_map[(stu_ward_code, off_code)]
        else:
            d_km = haversine_road_km(
                stu_ward["rep_lat"], stu_ward["rep_lng"], job["office_lat"], job["office_lng"]
            )

        eval_res = evaluate_job_for_student(student, student_skill_ids, job, d_km)
        reasons: List[str] = []
        soft_warnings: List[str] = []

        # 1. Điều kiện Khoảng cách & Ranh giới 50 km (tính trên d_km trước khi làm tròn, bao gồm đúng 50.0 km)
        w_mode = job["work_mode"]
        if d_km > 50.0:
            if w_mode != "Remote":
                reasons.append("over_50km_not_remote")
        else:
            if w_mode in ("Onsite", "Hybrid") and d_km > max_radius_km:
                reasons.append("exceeds_user_radius")

        # 2. Điều kiện mong muốn hình thức, cấp độ và mức lương
        if pref_mode not in ("Any", "", None) and w_mode != pref_mode:
            reasons.append("work_mode_mismatch")

        if allowed_levels and job["level"] not in allowed_levels:
            reasons.append("level_mismatch")

        if float(job["salary_max"]) < min_salary:
            reasons.append("below_min_salary")

        # 3. Điều kiện tuyển dụng tối thiểu của tin (Kỹ năng bắt buộc, GPA, Ngoại ngữ, Kinh nghiệm)
        missing_mand = eval_res["skill_analysis"]["mandatory_missing_count"] > 0
        gpa_low = stu_gpa < float(job["min_gpa"])
        eng_low = stu_eng < int(job["min_english_tier"])
        exp_low = stu_exp < int(job["min_exp_months"])

        if allow_soft_mismatch:
            if missing_mand:
                soft_warnings.append(REJECTION_REASON_LABELS["missing_mandatory_skills"])
            if gpa_low:
                soft_warnings.append(REJECTION_REASON_LABELS["below_min_gpa"])
            if eng_low:
                soft_warnings.append(REJECTION_REASON_LABELS["below_min_english"])
            if exp_low:
                soft_warnings.append(REJECTION_REASON_LABELS["below_min_experience"])
        else:
            if missing_mand:
                reasons.append("missing_mandatory_skills")
            if gpa_low:
                reasons.append("below_min_gpa")
            if eng_low:
                reasons.append("below_min_english")
            if exp_low:
                reasons.append("below_min_experience")

        if reasons:
            for r_code in reasons:
                reason_counts[r_code] = reason_counts.get(r_code, 0) + 1
            rejected_jobs_log.append({
                "job_id": job["id"],
                "job_code": job["job_code"],
                "title": job["title"],
                "company_short": job["company_short"],
                "office_name": job["office_name"],
                "work_mode": w_mode,
                "distance_km": round(d_km, 2),
                "reason_codes": reasons,
                "reasons_text": [REJECTION_REASON_LABELS[rc] for rc in reasons],
            })
        else:
            job_copy = dict(job)
            job_copy["evaluation"] = eval_res
            job_copy["soft_warnings"] = soft_warnings
            eligible_jobs.append(job_copy)

    filter_report = {
        "total_jobs": len(all_jobs),
        "eligible_count": len(eligible_jobs),
        "rejected_count": len(rejected_jobs_log),
        "max_radius_km": max_radius_km,
        "min_expected_salary": min_salary,
        "preferred_work_mode": pref_mode,
        "allow_soft_mismatch": allow_soft_mismatch,
        "reason_counts": reason_counts,
        "reason_labels": REJECTION_REASON_LABELS,
        "rejected_jobs_sample": rejected_jobs_log[:50],
    }
    return eligible_jobs, filter_report


def build_decision_explanation(job_item: Dict[str, Any]) -> Dict[str, List[str]]:
    cv = job_item["evaluation"]["criteria_values"]
    dist = job_item["evaluation"]["distance_info"]
    sa = job_item["evaluation"]["skill_analysis"]
    pb = job_item["evaluation"]["profile_breakdown"]

    strengths: List[str] = []
    notes: List[str] = list(job_item.get("soft_warnings", []))

    if sa["total_required"] == 0:
        strengths.append("Tin thực tập/tân binh không yêu cầu kỹ năng cứng đầu vào (C1 = 100 điểm).")
    elif cv["C1"] >= 85.0:
        strengths.append(f"Đáp ứng rất tốt kỹ năng ({cv['C1']}% — khớp {sa['matched_count']}/{sa['total_required']} kỹ năng).")
    else:
        strengths.append(f"Đã có đầy đủ kỹ năng bắt buộc (C1 = {cv['C1']}%, khớp {sa['matched_count']}/{sa['total_required']} kỹ năng).")

    strengths.append(f"Mức lương trung bình vị trí C2 = {cv['C2']} triệu/tháng (dải {job_item['salary_min']}–{job_item['salary_max']} triệu).")

    if job_item["work_mode"] == "Remote":
        strengths.append(
            f"Làm việc Remote (chi phí đi lại C3 = 0 km; khoảng cách tới {job_item['office_name']}: {dist['office_distance_km_display']} km - Ước tính)."
        )
    else:
        strengths.append(
            f"Khoảng cách một chiều tới {job_item['office_name']}: {dist['office_distance_km_display']} km - Ước tính ({job_item['work_mode']})."
        )

    strengths.append(f"Điểm Hồ sơ C4 = {cv['C4']}/10 (Ngành: {pb['major_score']}/10, KN: {pb['experience_score']}/10, NN: {pb['english_score']}/10, GPA: {pb['gpa_score']}/10).")

    if sa["missing_count"] > 0:
        opt_names = [s["skill_name"] for s in sa["missing_skills"]]
        notes.append(f"Có thể học thêm kỹ năng ưu tiên để đạt 100 điểm C1: {', '.join(opt_names)}.")

    return {"strengths": strengths, "warnings": notes}


def run_topsis_and_saw(
    eligible_jobs: List[Dict[str, Any]],
    weights: List[float],
    criteria_types: List[str],
    criteria_codes: List[str],
) -> Dict[str, Any]:
    """
    Xếp hạng các phương án đủ điều kiện bằng TOPSIS và đối chứng SAW:
    - Xử lý chuẩn xác tập rỗng (m = 0), tập 1 phương án (m = 1 -> C* = 1.0, SAW = 1.0),
      và các cột đồng giá trị (mẫu số = 0).
    - Phá vỡ đồng điểm tất định đồng nhất giữa Python và JavaScript.
    """
    m = len(eligible_jobs)
    n = len(criteria_codes)
    w_arr = np.array(weights, dtype=float)
    w_sum = float(w_arr.sum())
    W = w_arr / w_sum if w_sum > 0 else np.ones(n, dtype=float) / n

    if m == 0:
        return {
            "ranked_jobs": [],
            "matrices": {
                "criteria_codes": criteria_codes,
                "criteria_types": criteria_types,
                "weights": [round(float(w), 6) for w in W],
                "column_norms": [0.0] * n,
                "ideal_best": [0.0] * n,
                "ideal_worst": [0.0] * n,
                "inspector_rows": [],
            },
        }

    X = np.zeros((m, n), dtype=float)
    for i, item in enumerate(eligible_jobs):
        for j, code in enumerate(criteria_codes):
            X[i, j] = float(item["evaluation"]["criteria_raw"][code])

    # Bước 2: Chuẩn hóa Euclid theo cột (nếu cả cột bằng 0, ví dụ mọi phương án đều Remote C3=0, thì r_ij = 0)
    col_norms = np.sqrt(np.sum(X ** 2, axis=0))
    R = np.zeros((m, n), dtype=float)
    for j in range(n):
        if col_norms[j] > 0.0:
            R[:, j] = X[:, j] / col_norms[j]
        else:
            R[:, j] = 0.0

    # Bước 3: Ma trận chuẩn hóa có trọng số
    V = R * W

    # Bước 4: Giải pháp lý tưởng tốt (A+) và xấu (A-)
    ideal_best = np.zeros(n, dtype=float)
    ideal_worst = np.zeros(n, dtype=float)
    for j in range(n):
        if criteria_types[j] == "BENEFIT":
            ideal_best[j] = float(np.max(V[:, j]))
            ideal_worst[j] = float(np.min(V[:, j]))
        else:  # COST (C3: Khoảng cách)
            ideal_best[j] = float(np.min(V[:, j]))
            ideal_worst[j] = float(np.max(V[:, j]))

    # Bước 5 & 6: Khoảng cách Euclid D+, D- và hệ số tương tự C*
    # Khi D+ + D- == 0 (ví dụ chỉ có 1 phương án hoặc mọi phương án trùng điểm nhau trên mọi tiêu chí), phương án nằm ngay tại A+ -> C* = 1.0
    d_plus = np.sqrt(np.sum((V - ideal_best) ** 2, axis=1))
    d_minus = np.sqrt(np.sum((V - ideal_worst) ** 2, axis=1))
    denom = d_plus + d_minus
    denom_safe = np.where(denom > 1e-15, denom, 1.0)
    c_star = np.where(denom > 1e-15, d_minus / denom_safe, 1.0)

    # Tính SAW (Simple Additive Weighting) chuẩn hóa Min-Max để đối chiếu
    saw_scores = np.zeros(m, dtype=float)
    for j in range(n):
        c_min = float(np.min(X[:, j]))
        c_max = float(np.max(X[:, j]))
        if c_max - c_min > 1e-15:
            if criteria_types[j] == "BENEFIT":
                norm_col = (X[:, j] - c_min) / (c_max - c_min)
            else:
                norm_col = (c_max - X[:, j]) / (c_max - c_min)
        else:
            norm_col = np.ones(m, dtype=float)
        saw_scores += W[j] * norm_col

    # Xếp hạng SAW có quy tắc phá đồng điểm tất định
    saw_indices = list(range(m))
    saw_indices.sort(
        key=lambda idx: (
            -rhu(float(saw_scores[idx]), 9),
            -rhu(float(X[idx, 0]), 6),
            -rhu(float(X[idx, 1]), 6),
            rhu(float(X[idx, 2]), 6),
            -rhu(float(X[idx, 3]), 6),
            eligible_jobs[idx]["job_code"],
        )
    )
    saw_rank_map = {job_idx: rk + 1 for rk, job_idx in enumerate(saw_indices)}

    enriched: List[Dict[str, Any]] = []
    for i, item in enumerate(eligible_jobs):
        job_copy = dict(item)
        job_copy["topsis"] = {
            "d_plus": rhu(float(d_plus[i]), 6),
            "d_minus": rhu(float(d_minus[i]), 6),
            "c_star": rhu(float(c_star[i]), 6),
            "match_percentage": rhu(float(c_star[i]) * 100.0, 2),
            "saw_score": rhu(float(saw_scores[i]), 6),
            "saw_rank": int(saw_rank_map[i]),
            "raw_vector": [rhu(float(x), 4) for x in X[i]],
            "normalized_vector": [rhu(float(r), 6) for r in R[i]],
            "weighted_vector": [rhu(float(v), 6) for v in V[i]],
        }
        enriched.append(job_copy)

    # Sắp xếp TOPSIS tất định đồng bộ giữa Python & JS
    enriched.sort(
        key=lambda item: (
            -rhu(float(item["topsis"]["c_star"]), 9),
            -rhu(float(item["evaluation"]["criteria_raw"]["C1"]), 6),
            -rhu(float(item["evaluation"]["criteria_raw"]["C2"]), 6),
            rhu(float(item["evaluation"]["criteria_raw"]["C3"]), 6),
            -rhu(float(item["evaluation"]["criteria_raw"]["C4"]), 6),
            item["job_code"],
        )
    )

    for rank_idx, item in enumerate(enriched, start=1):
        item["topsis"]["rank"] = rank_idx
        item["decision_explanation"] = build_decision_explanation(item)

    inspector_rows = [
        {
            "job_id": item["id"],
            "job_code": item["job_code"],
            "title": item["title"],
            "company_short": item["company_short"],
            "office_name": item["office_name"],
            "work_mode": item["work_mode"],
            "rank": item["topsis"]["rank"],
            "saw_rank": item["topsis"]["saw_rank"],
            "raw": item["topsis"]["raw_vector"],
            "normalized": item["topsis"]["normalized_vector"],
            "weighted": item["topsis"]["weighted_vector"],
            "d_plus": item["topsis"]["d_plus"],
            "d_minus": item["topsis"]["d_minus"],
            "c_star": item["topsis"]["c_star"],
            "saw_score": item["topsis"]["saw_score"],
        }
        for item in enriched[:20]
    ]

    return {
        "ranked_jobs": enriched,
        "matrices": {
            "criteria_codes": criteria_codes,
            "criteria_types": criteria_types,
            "weights": [round(float(w), 6) for w in W],
            "column_norms": [round(float(cn), 6) for cn in col_norms],
            "ideal_best": [round(float(v), 6) for v in ideal_best],
            "ideal_worst": [round(float(v), 6) for v in ideal_worst],
            "inspector_rows": inspector_rows,
        },
    }


def aggregate_skill_gap_recommendations(
    all_jobs: List[Dict[str, Any]],
    ranked_jobs: List[Dict[str, Any]],
    student_skill_ids: Set[int],
    student: Dict[str, Any],
    dist_map: Dict[Tuple[str, str], float],
    max_radius_km: float,
) -> List[Dict[str, Any]]:
    """
    Gợi ý các kỹ năng chưa tích có giá trị cao nhất:
    - Ưu tiên kỹ năng bắt buộc giúp mở khóa các việc làm đang bị loại (trong bán kính hoặc Remote)
    - Kết hợp kỹ năng ưu tiên giúp nâng điểm C1 cho các việc đã đủ điều kiện
    """
    skill_stats: Dict[int, Dict[str, Any]] = {}
    stu_ward_code = str(student.get("ward_code", "HN_KIM_LIEN"))

    for job in all_jobs:
        d_km = dist_map.get((stu_ward_code, job["office_code"]), 999.0)
        geo_ok = (job["work_mode"] == "Remote") or (d_km <= min(50.0, max_radius_km))
        if not geo_ok:
            continue

        for js in job.get("required_skills", []):
            sid = int(js["skill_id"])
            if sid in student_skill_ids:
                continue
            if sid not in skill_stats:
                skill_stats[sid] = {
                    "skill_id": sid,
                    "skill_name": js["skill_name"],
                    "category": js["skill_category"],
                    "unlocks_mandatory_jobs": 0,
                    "boosts_optional_jobs": 0,
                    "total_weight_impact": 0.0,
                    "sample_jobs": [],
                }
            entry = skill_stats[sid]
            if int(js["is_mandatory"]) == 1:
                entry["unlocks_mandatory_jobs"] += 1
            else:
                entry["boosts_optional_jobs"] += 1
            entry["total_weight_impact"] = round(entry["total_weight_impact"] + float(js["weight"]), 2)
            if len(entry["sample_jobs"]) < 3:
                entry["sample_jobs"].append(f"{job['title']} ({job['company_short']})")

    recs = list(skill_stats.values())
    recs.sort(
        key=lambda x: (x["unlocks_mandatory_jobs"], x["total_weight_impact"], x["boosts_optional_jobs"]),
        reverse=True,
    )
    return recs[:12]


def resolve_student_payload(
    conn: sqlite3.Connection,
    payload: Dict[str, Any],
    wards_map: Dict[str, Dict[str, Any]],
    majors_map: Dict[str, Dict[str, Any]],
) -> Tuple[Dict[str, Any], Set[int]]:
    cur = conn.cursor()
    student_data = payload.get("student")

    if not student_data and payload.get("student_id"):
        cur.execute("SELECT * FROM student_profiles WHERE id = ?", (int(payload["student_id"]),))
        row = cur.fetchone()
        if row:
            student_data = dict(row)
            cur.execute("SELECT skill_id FROM student_skills WHERE student_id = ? ORDER BY skill_id ASC", (student_data["id"],))
            student_data["skill_ids"] = [int(r["skill_id"]) for r in cur.fetchall()]

    if not student_data:
        raise ValueError("Cần cung cấp thông tin hồ sơ sinh viên (student hoặc student_id).")

    student_data = dict(student_data)
    major_code = str(student_data.get("major_code", "IT1"))
    major_info = majors_map.get(major_code) or next(iter(majors_map.values()))
    student_data["major_code"] = major_info["code"]
    student_data["major_name"] = major_info["name"]
    student_data["domain_group"] = major_info["domain_group"]
    student_data["school_faculty"] = major_info["school_faculty"]

    ward_code = str(student_data.get("ward_code", "HN_KIM_LIEN"))
    ward_info = wards_map.get(ward_code) or wards_map.get("HN_KIM_LIEN") or next(iter(wards_map.values()))
    student_data["ward_code"] = ward_info["code"]
    student_data["ward_name"] = ward_info["name"]
    student_data["province_code"] = ward_info["province_code"]
    student_data["province_name"] = ward_info["province_name"]

    street = (student_data.get("street_address") or "").strip()
    student_data["full_address"] = (
        f"{street}, {ward_info['name']}, {ward_info['province_name']}"
        if street
        else f"{ward_info['name']}, {ward_info['province_name']}"
    )

    skill_ids: Set[int] = set()
    if "skill_ids" in student_data and isinstance(student_data["skill_ids"], list):
        skill_ids = {int(sid) for sid in student_data["skill_ids"]}
    elif "skills" in student_data and isinstance(student_data["skills"], list):
        for sk in student_data["skills"]:
            if isinstance(sk, dict) and "skill_id" in sk:
                skill_ids.add(int(sk["skill_id"]))
            elif isinstance(sk, (int, str)):
                skill_ids.add(int(sk))

    student_data["skill_ids"] = sorted(skill_ids)
    return student_data, skill_ids


def run_dss_pipeline(
    payload: Dict[str, Any],
    db_path: Path = DB_DEFAULT_PATH,
    return_all_ranked: bool = False,
) -> Dict[str, Any]:
    """Điều phối toàn bộ luồng xử lý HUST CareerDSS v2.0 (4 tiêu chí)."""
    conn = get_db_connection(db_path)
    cur = conn.cursor()

    cur.execute("SELECT * FROM criteria ORDER BY sort_order ASC")
    criteria_rows = [dict(r) for r in cur.fetchall()]
    criteria_codes = [r["code"] for r in criteria_rows]
    criteria_types = [r["type"] for r in criteria_rows]

    all_jobs, dist_map, wards_map, majors_map = load_catalog_maps(conn)
    student_data, student_skill_ids = resolve_student_payload(conn, payload, wards_map, majors_map)

    preset_key = payload.get("ahp_preset") or student_data.get("persona_preset", "default_40_30_20_10")
    ahp_matrix = payload.get("ahp_matrix")
    if not ahp_matrix:
        ahp_matrix = AHP_PRESETS.get(preset_key, AHP_PRESETS["default_40_30_20_10"])["matrix"]

    ahp_result = calculate_ahp(ahp_matrix, criteria_codes)

    custom_weights = payload.get("direct_weights")
    if custom_weights and len(custom_weights) == len(criteria_codes):
        w_sum = sum(float(x) for x in custom_weights)
        active_weights = [float(x) / w_sum for x in custom_weights] if w_sum > 0 else ahp_result["weights"]
    else:
        active_weights = ahp_result["weights"]

    constraints = payload.get("constraints", {})
    eligible_jobs, filter_report = filter_and_evaluate_jobs(
        all_jobs=all_jobs,
        dist_map=dist_map,
        wards_map=wards_map,
        student=student_data,
        student_skill_ids=student_skill_ids,
        constraints=constraints,
    )

    topsis_res = run_topsis_and_saw(
        eligible_jobs=eligible_jobs,
        weights=active_weights,
        criteria_types=criteria_types,
        criteria_codes=criteria_codes,
    )
    ranked_all = topsis_res["ranked_jobs"]

    skill_roadmap = aggregate_skill_gap_recommendations(
        all_jobs=all_jobs,
        ranked_jobs=ranked_all,
        student_skill_ids=student_skill_ids,
        student=student_data,
        dist_map=dist_map,
        max_radius_km=filter_report["max_radius_km"],
    )

    conn.close()

    return {
        "model_version": "v2_4criteria",
        "student": student_data,
        "criteria": criteria_rows,
        "ahp": ahp_result,
        "filter_report": filter_report,
        "topsis_matrices": topsis_res["matrices"],
        "ranked_jobs": ranked_all if return_all_ranked else ranked_all[:50],
        "total_ranked": len(ranked_all),
        "skill_gap_roadmap": skill_roadmap,
    }


def run_what_if_simulation(
    payload: Dict[str, Any],
    db_path: Path = DB_DEFAULT_PATH,
) -> Dict[str, Any]:
    """
    Mô phỏng What-If khi sinh viên tích thêm kỹ năng mới (hoặc thay đổi ngoại ngữ / kinh nghiệm / trọng số):
    - So sánh toàn bộ tập đủ điều kiện trước và sau mô phỏng
    - Đánh dấu rõ các việc làm "Mới đủ điều kiện" (newly_eligible = True)
    """
    baseline_res = run_dss_pipeline(payload, db_path=db_path, return_all_ranked=True)

    sim_payload = json.loads(json.dumps(payload))
    sim_student = dict(baseline_res["student"])
    sim_skill_ids = set(int(sid) for sid in sim_student.get("skill_ids", []))

    for item in payload.get("added_skill_ids", []):
        sim_skill_ids.add(int(item))
    for item in payload.get("added_skills", []):
        if isinstance(item, dict) and "skill_id" in item:
            sim_skill_ids.add(int(item["skill_id"]))
        elif isinstance(item, (int, str)):
            sim_skill_ids.add(int(item))

    sim_student["skill_ids"] = sorted(sim_skill_ids)

    if payload.get("simulated_english_tier") is not None:
        sim_student["english_tier"] = int(payload["simulated_english_tier"])
    if payload.get("simulated_internship_months") is not None:
        sim_student["internship_months"] = int(payload["simulated_internship_months"])
    if payload.get("simulated_gpa") is not None:
        sim_student["gpa"] = float(payload["simulated_gpa"])

    sim_payload["student"] = sim_student
    if payload.get("simulated_weights"):
        sim_payload["direct_weights"] = payload["simulated_weights"]
    if payload.get("simulated_ahp_matrix"):
        sim_payload["ahp_matrix"] = payload["simulated_ahp_matrix"]

    simulated_res = run_dss_pipeline(sim_payload, db_path=db_path, return_all_ranked=True)

    base_map = {
        int(j["id"]): {
            "rank": int(j["topsis"]["rank"]),
            "c_star": float(j["topsis"]["c_star"]),
            "c1_skill": float(j["evaluation"]["criteria_values"]["C1"]),
            "c2_salary": float(j["evaluation"]["criteria_values"]["C2"]),
            "c4_profile": float(j["evaluation"]["criteria_values"]["C4"]),
        }
        for j in baseline_res["ranked_jobs"]
    }

    newly_eligible_count = sum(1 for j in simulated_res["ranked_jobs"] if int(j["id"]) not in base_map)

    comparison_list: List[Dict[str, Any]] = []
    for sim_job in simulated_res["ranked_jobs"][:30]:
        jid = int(sim_job["id"])
        b_info = base_map.get(jid)
        is_newly_eligible = b_info is None
        old_rank = b_info["rank"] if b_info else None
        new_rank = int(sim_job["topsis"]["rank"])
        old_c_star = b_info["c_star"] if b_info else None
        new_c_star = float(sim_job["topsis"]["c_star"])

        comparison_list.append({
            "job_id": jid,
            "job_code": sim_job["job_code"],
            "title": sim_job["title"],
            "company_short": sim_job["company_short"],
            "office_name": sim_job["office_name"],
            "work_mode": sim_job["work_mode"],
            "level": sim_job["level"],
            "newly_eligible": is_newly_eligible,
            "old_rank": old_rank,
            "new_rank": new_rank,
            "rank_delta": (old_rank - new_rank) if old_rank is not None else None,
            "old_c_star": round(old_c_star, 4) if old_c_star is not None else None,
            "new_c_star": round(new_c_star, 4),
            "c_star_delta": round(new_c_star - old_c_star, 4) if old_c_star is not None else None,
            "old_skill_score": b_info["c1_skill"] if b_info else None,
            "new_skill_score": sim_job["evaluation"]["criteria_values"]["C1"],
            "salary_avg": sim_job["evaluation"]["criteria_values"]["C2"],
            "distance_km": sim_job["evaluation"]["distance_info"]["office_distance_km_display"],
            "new_profile_score": sim_job["evaluation"]["criteria_values"]["C4"],
        })

    return {
        "baseline_eligible_count": baseline_res["total_ranked"],
        "simulated_eligible_count": simulated_res["total_ranked"],
        "newly_eligible_count": newly_eligible_count,
        "baseline_top5": baseline_res["ranked_jobs"][:5],
        "simulated_top5": simulated_res["ranked_jobs"][:5],
        "comparison": comparison_list,
        "simulated_weights": simulated_res["topsis_matrices"]["weights"],
    }
