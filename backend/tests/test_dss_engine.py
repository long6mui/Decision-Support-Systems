# -*- coding: utf-8 -*-
"""
Bộ kiểm thử nghiệm thu toàn diện cho HUST CareerDSS v2.0:
1. Toàn vẹn khóa ngoại SQLite, độ phủ 100% khoảng cách (ward_code, office_code) và bảo toàn lịch sử dss_sessions.
2. Tạo, đọc, sửa và xóa hồ sơ thử nghiệm qua giao dịch SQLite (/api/students logic).
3. Tra cứu địa chỉ cũ "Ngã Tư Sở" -> nhiều xã/phường mới (bao gồm Phường Kim Liên - 319 Tây Sơn).
4. Kiểm thử biên khoảng cách chính xác 49.9 / 50.0 / 50.1 km, xuyên ranh giới tỉnh và chế độ >50 km chỉ nhận Remote.
5. Kiểm chứng đầy đủ 9 lý do loại tin tuyển dụng và giữ nguyên tập rỗng khi 0 tin đạt.
6. Kiểm chứng công thức C1 (nhị phân + tin 0 kỹ năng = 100), C2 (trung bình lương), C3 (Onsite/Hybrid=km, Remote=0),
   C4 (0.20*NN + 0.25*KN + 0.15*GPA + 0.40*Ngành với ma trận 10/8/4), AHP 4x4 (40/30/20/10, RI=0.90).
7. Kiểm chứng trường hợp biên TOPSIS/SAW: tập rỗng, 1 phương án, đồng điểm và việc "Mới đủ điều kiện" trong What-If.
8. Đối chiếu đồng nhất 100% giữa Python Engine và JavaScript Engine (chạy trực tiếp bằng Node.js).
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.database.export_frontend_snapshot import DUMP_JSON_PATH, export_all
from backend.database.seed_data import DB_PATH, init_database
from backend.main import create_or_update_student, fetch_students_from_db
from backend.services.dss_engine import (
    AHP_PRESETS,
    REJECTION_REASON_LABELS,
    calculate_ahp,
    compute_major_score,
    get_db_connection,
    run_dss_pipeline,
    run_topsis_and_saw,
    run_what_if_simulation,
)


class TestCareerDSSv2(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_database(preserve_history=True)
        export_all()

    def test_01_sqlite_integrity_distance_coverage_and_history(self):
        """Kiểm tra khóa ngoại, độ phủ khoảng cách 100% và bảo toàn lịch sử phiên sau nâng cấp."""
        conn = get_db_connection(DB_PATH)
        cur = conn.cursor()

        cur.execute("PRAGMA foreign_key_check;")
        self.assertEqual(cur.fetchall(), [], "Không được phép có bất kỳ vi phạm khóa ngoại nào.")

        cur.execute("SELECT COUNT(*) AS cnt FROM provinces")
        self.assertEqual(cur.fetchone()["cnt"], 34)

        cur.execute("SELECT COUNT(*) AS cnt FROM wards WHERE province_code = 'HN'")
        self.assertEqual(cur.fetchone()["cnt"], 126, "Hà Nội phải có đúng 126 xã/phường mới.")

        cur.execute("SELECT COUNT(*) AS w_cnt FROM wards")
        w_cnt = cur.fetchone()["w_cnt"]
        cur.execute("SELECT COUNT(*) AS o_cnt FROM offices")
        o_cnt = cur.fetchone()["o_cnt"]
        cur.execute("SELECT COUNT(*) AS d_cnt FROM ward_office_distances")
        d_cnt = cur.fetchone()["d_cnt"]
        self.assertEqual(d_cnt, w_cnt * o_cnt, "Bảng khoảng cách phải phủ 100% cặp (ward, office).")

        # Kiểm tra nâng cấp lần nữa vẫn giữ nguyên số bản ghi lịch sử dss_sessions
        cur.execute("SELECT COUNT(*) AS s_cnt FROM dss_sessions")
        before_sessions = cur.fetchone()["s_cnt"]
        conn.close()

        stats = init_database(preserve_history=True)
        self.assertEqual(stats["restored_sessions_count"], before_sessions)
        export_all()

    def test_02_create_read_update_student_transaction(self):
        """Kiểm tra tạo mới, đọc lại và cập nhật hồ sơ sinh viên cùng kỹ năng trong giao dịch SQLite."""
        created = create_or_update_student(
            {
                "full_name": "Sinh viên Kiểm thử Tự động",
                "student_code": "TEST2026",
                "major_code": "IT1",
                "gpa": 3.4,
                "english_tier": 4,
                "english_cert": "IELTS 6.5",
                "internship_months": 5,
                "ward_code": "HN_KIM_LIEN",
                "street_address": "Số 319 Tây Sơn",
                "min_expected_salary": 12.0,
                "max_radius_km": 25.0,
                "preferred_work_mode": "Any",
                "skill_ids": [1, 7, 33],
            },
            student_id=None,
        )
        new_id = int(created["id"])
        self.assertEqual(created["is_sample"], 0)
        self.assertEqual(created["province_code"], "HN")
        self.assertEqual(created["skill_ids"], [1, 7, 33])

        updated = create_or_update_student(
            {
                "full_name": "Sinh viên Kiểm thử Đã Sửa",
                "student_code": "TEST2026",
                "major_code": "EE2",
                "gpa": 3.5,
                "english_tier": 5,
                "internship_months": 6,
                "ward_code": "HCM_SAI_GON",
                "street_address": "Số 1 Nguyễn Huệ",
                "min_expected_salary": 14.0,
                "max_radius_km": 30.0,
                "preferred_work_mode": "Hybrid",
                "skill_ids": [1, 4, 45],
            },
            student_id=new_id,
        )
        self.assertEqual(updated["full_name"], "Sinh viên Kiểm thử Đã Sửa")
        self.assertEqual(updated["province_code"], "HCM")
        self.assertEqual(updated["skill_ids"], [1, 4, 45])

        # Dọn dẹp hồ sơ test để giữ sạch DB mẫu
        conn = get_db_connection(DB_PATH)
        with conn:
            conn.execute("DELETE FROM student_profiles WHERE id = ?", (new_id,))
        after = fetch_students_from_db(conn, new_id)
        conn.close()
        self.assertEqual(after, [])

    def test_03_legacy_address_nga_tu_so_and_boundary_499_500_501(self):
        """Kiểm tra tra cứu địa chỉ cũ Ngã Tư Sở (1-nhiều) và các mốc biên chính xác 49.9 / 50.0 / 50.1 km."""
        conn = get_db_connection(DB_PATH)
        cur = conn.cursor()

        cur.execute(
            "SELECT ward_code FROM legacy_address_aliases WHERE legacy_keyword LIKE '%Ngã Tư Sở%'"
        )
        mapped_wards = {r["ward_code"] for r in cur.fetchall()}
        self.assertTrue({"HN_KIM_LIEN", "HN_DONG_DA", "HN_KHUONG_DINH"}.issubset(mapped_wards))

        # Kiểm tra khoảng cách chính xác tới OFF_FPT_CG (FPT Tower Cầu Giấy)
        cur.execute(
            """
            SELECT ward_code, distance_km FROM ward_office_distances
            WHERE office_code = 'OFF_FPT_CG' AND ward_code IN ('BN_LUONG_TAI_499', 'HY_PHO_HIEN', 'PT_VINH_YEN')
            """
        )
        dists = {r["ward_code"]: float(r["distance_km"]) for r in cur.fetchall()}
        conn.close()

        self.assertAlmostEqual(dists["BN_LUONG_TAI_499"], 49.9, places=6)
        self.assertAlmostEqual(dists["HY_PHO_HIEN"], 50.0, places=6)
        self.assertAlmostEqual(dists["PT_VINH_YEN"], 50.1, places=6)

        # Lấy toàn bộ kỹ năng để chỉ kiểm tra riêng hiệu ứng bán kính 50.0 km tại văn phòng OFF_FPT_CG
        all_skill_ids = list(range(1, 66))
        base_stu = {
            "full_name": "Test Boundary",
            "major_code": "IT1",
            "gpa": 3.8,
            "english_tier": 6,
            "internship_months": 24,
            "skill_ids": all_skill_ids,
        }

        # Tại 49.9 km và đúng 50.0 km (bán kính chọn = 50 km): việc Onsite/Hybrid ở OFF_FPT_CG ĐƯỢC XÉT
        for w_code in ("BN_LUONG_TAI_499", "HY_PHO_HIEN"):
            res_in = run_dss_pipeline(
                {
                    "student": {**base_stu, "ward_code": w_code},
                    "constraints": {"max_radius_km": 50.0, "min_expected_salary": 0.0},
                },
                return_all_ranked=True,
            )
            fpt_cg_non_remote = [
                j for j in res_in["ranked_jobs"]
                if j["office_code"] == "OFF_FPT_CG" and j["work_mode"] in ("Onsite", "Hybrid")
            ]
            self.assertGreater(len(fpt_cg_non_remote), 0, f"Mốc {w_code} <= 50km phải nhận việc Onsite/Hybrid tại OFF_FPT_CG.")

        # Tại 50.1 km: mọi việc Onsite/Hybrid tại OFF_FPT_CG PHẢI BỊ LOẠI do > 50.0 km
        res_out = run_dss_pipeline(
            {
                "student": {**base_stu, "ward_code": "PT_VINH_YEN"},
                "constraints": {"max_radius_km": 50.0, "min_expected_salary": 0.0},
            },
            return_all_ranked=True,
        )
        fpt_cg_non_remote_out = [
            j for j in res_out["ranked_jobs"]
            if j["office_code"] == "OFF_FPT_CG" and j["work_mode"] in ("Onsite", "Hybrid")
        ]
        self.assertEqual(len(fpt_cg_non_remote_out), 0, "Mốc 50.1 km không được lọt việc Onsite/Hybrid tại OFF_FPT_CG.")

        # Tại Đà Nẵng (Hồ sơ mẫu #9, >700 km tới cả HN & TP.HCM): 100% việc lọt vào bảng xếp hạng phải là Remote
        res_dn = run_dss_pipeline({"student_id": 9}, return_all_ranked=True)
        self.assertGreater(len(res_dn["ranked_jobs"]), 0)
        for j in res_dn["ranked_jobs"]:
            self.assertEqual(j["work_mode"], "Remote")
            self.assertEqual(j["evaluation"]["criteria_values"]["C3"], 0.0)
            self.assertGreater(j["evaluation"]["distance_info"]["office_distance_km_display"], 500.0)

    def test_04_all_9_rejection_reasons_and_empty_result_preserved(self):
        """Xác nhận cả 9 lý do loại đều hoạt động chính xác và giữ nguyên tập rỗng khi không có tin đạt."""
        # Tạo sinh viên có điều kiện khắt khe để kích hoạt đồng loạt các lý do loại và trả về 0 kết quả
        res_empty = run_dss_pipeline(
            {
                "student": {
                    "full_name": "SV Điều kiện Rỗng",
                    "major_code": "IT1",
                    "gpa": 2.0,
                    "english_tier": 1,
                    "internship_months": 0,
                    "ward_code": "HN_KIM_LIEN",
                    "skill_ids": [],
                },
                "constraints": {
                    "max_radius_km": 2.0,
                    "min_expected_salary": 24.0,
                    "preferred_work_mode": "Onsite",
                    "levels": ["Junior"],
                },
            }
        )
        self.assertEqual(res_empty["ranked_jobs"], [], "Khi 0 việc thỏa mãn phải giữ nguyên tập rỗng.")
        rc = res_empty["filter_report"]["reason_counts"]
        for key in REJECTION_REASON_LABELS:
            self.assertIn(key, rc)
            self.assertGreater(rc[key], 0, f"Lý do loại '{key}' chưa được ghi nhận.")

    def test_05_ahp_4x4_criteria_formulas_and_major_matrix(self):
        """Kiểm chứng AHP 4x4 mặc định 40/30/20/10, ma trận điểm Ngành 10/8/4 và tin 0 kỹ năng = 100 điểm."""
        ahp_def = calculate_ahp(AHP_PRESETS["default_40_30_20_10"]["matrix"])
        self.assertEqual(ahp_def["weights_display"], [0.4, 0.3, 0.2, 0.1])
        self.assertEqual(ahp_def["ri"], 0.90)
        self.assertAlmostEqual(ahp_def["cr"], 0.0, places=6)
        self.assertTrue(ahp_def["is_consistent"])

        # Kiểm tra ma trận không nhất quán CR >= 0.10
        ahp_bad = calculate_ahp([
            [1.0, 7.0, 0.2, 4.0],
            [1 / 7.0, 1.0, 6.0, 3.0],
            [5.0, 1 / 6.0, 1.0, 2.0],
            [0.25, 1 / 3.0, 0.5, 1.0],
        ])
        self.assertFalse(ahp_bad["is_consistent"])
        self.assertGreaterEqual(ahp_bad["cr"], 0.10)
        self.assertGreater(len(ahp_bad["inconsistency_hints"]), 0)

        # Kiểm tra điểm Ngành hai chiều 10 / 8 / 4
        self.assertEqual(compute_major_score("IT1", "IT_HUST", "IT", "IT1"), 10.0)
        self.assertEqual(compute_major_score("EE2", "AUTOMATION", "IT", "IT1"), 8.0)
        self.assertEqual(compute_major_score("ME1", "OTHER", "IT", "IT1"), 4.0)

        self.assertEqual(compute_major_score("EE2", "AUTOMATION", "AUTOMATION", "EE2"), 10.0)
        self.assertEqual(compute_major_score("IT2", "IT_HUST", "AUTOMATION", "EE2"), 8.0)
        self.assertEqual(compute_major_score("EM2", "OTHER", "AUTOMATION", "EE2"), 4.0)

        self.assertEqual(compute_major_score("ME1", "OTHER", "OTHER", "ME1"), 10.0)
        self.assertEqual(compute_major_score("IT1", "IT_HUST", "OTHER", "ME1"), 4.0)

        # Kiểm tra tin không yêu cầu kỹ năng nhận C1 = 100 điểm
        res_no_skill = run_dss_pipeline(
            {
                "student": {
                    "full_name": "SV Chưa tích kỹ năng",
                    "major_code": "IT1",
                    "gpa": 3.0,
                    "english_tier": 3,
                    "internship_months": 0,
                    "ward_code": "HN_CAU_GIAY",
                    "skill_ids": [],
                },
                "constraints": {"max_radius_km": 25.0, "min_expected_salary": 5.0},
            }
        )
        self.assertGreaterEqual(len(res_no_skill["ranked_jobs"]), 1)
        for j in res_no_skill["ranked_jobs"]:
            self.assertEqual(j["evaluation"]["skill_analysis"]["total_required"], 0)
            self.assertEqual(j["evaluation"]["criteria_values"]["C1"], 100.0)

    def test_06_single_alternative_ties_and_what_if_newly_eligible(self):
        """Kiểm tra trường hợp 1 phương án duy nhất, đồng điểm và gắn nhãn Mới đủ điều kiện trong What-If."""
        mock_job_a = {
            "id": 901,
            "job_code": "JOB-901",
            "title": "Job A",
            "company_short": "FPT Software",
            "office_name": "FPT Tower",
            "work_mode": "Onsite",
            "salary_min": 10.0,
            "salary_max": 16.0,
            "evaluation": {
                "criteria_raw": {"C1": 80.0, "C2": 13.0, "C3": 5.0, "C4": 9.0},
                "criteria_values": {"C1": 80.0, "C2": 13.0, "C3": 5.0, "C4": 9.0},
                "distance_info": {"office_distance_km_display": 5.0, "is_over_50km": False},
                "skill_analysis": {"matched_count": 2, "missing_count": 0, "total_required": 2, "missing_skills": []},
                "profile_breakdown": {"major_score": 10, "experience_score": 8, "english_score": 8, "gpa_score": 8},
            },
        }
        # 1 phương án duy nhất
        single_res = run_topsis_and_saw(
            [mock_job_a],
            [0.4, 0.3, 0.2, 0.1],
            ["BENEFIT", "BENEFIT", "COST", "BENEFIT"],
            ["C1", "C2", "C3", "C4"],
        )
        self.assertEqual(len(single_res["ranked_jobs"]), 1)
        self.assertEqual(single_res["ranked_jobs"][0]["topsis"]["c_star"], 1.0)
        self.assertEqual(single_res["ranked_jobs"][0]["topsis"]["saw_score"], 1.0)

        # 2 phương án đồng điểm hoàn toàn -> sắp xếp tất định theo job_code
        mock_job_b = json.loads(json.dumps(mock_job_a))
        mock_job_b["id"] = 902
        mock_job_b["job_code"] = "JOB-900"
        tie_res = run_topsis_and_saw(
            [mock_job_a, mock_job_b],
            [0.4, 0.3, 0.2, 0.1],
            ["BENEFIT", "BENEFIT", "COST", "BENEFIT"],
            ["C1", "C2", "C3", "C4"],
        )
        self.assertEqual(tie_res["ranked_jobs"][0]["job_code"], "JOB-900")
        self.assertEqual(tie_res["ranked_jobs"][1]["job_code"], "JOB-901")

        # What-If mở khóa việc mới đủ điều kiện (ví dụ Hồ sơ #1 tích thêm Java & Spring Boot: skill_id 2 và 15)
        wif = run_what_if_simulation({"student_id": 1, "added_skill_ids": [2, 15, 9]})
        self.assertGreater(wif["newly_eligible_count"], 0)
        self.assertTrue(any(row["newly_eligible"] for row in wif["comparison"]))

    def test_07_python_and_javascript_engine_exact_parity(self):
        """Đối chiếu trực tiếp kết quả giữa Python và Node.js (dss_client_engine.js) trên cả 10 hồ sơ mẫu và What-If."""
        js_runner_code = r"""
const fs = require('fs');
const engine = require('./frontend/src/dss_client_engine.js');
const snapshot = JSON.parse(fs.readFileSync('./backend/database/full_dataset_dump.json', 'utf8'));

const results = {};
for (let id = 1; id <= 10; id++) {
  const r = engine.runPipelineLocal(snapshot, { student_id: id }, true);
  results['stu_' + id] = {
    eligible_count: r.filter_report.eligible_count,
    weights: r.ahp.weights_display,
    cr: r.ahp.cr,
    jobs: r.ranked_jobs.map(j => ({
      job_code: j.job_code,
      rank: j.topsis.rank,
      saw_rank: j.topsis.saw_rank,
      c_star: j.topsis.c_star,
      saw_score: j.topsis.saw_score,
      cv: j.evaluation.criteria_values
    }))
  };
}
const wif = engine.runWhatIfLocal(snapshot, { student_id: 1, added_skill_ids: [2, 15, 9] });
results['whatif_1'] = {
  baseline_eligible_count: wif.baseline_eligible_count,
  simulated_eligible_count: wif.simulated_eligible_count,
  newly_eligible_count: wif.newly_eligible_count,
  top5_codes: wif.comparison.slice(0, 5).map(x => ({ code: x.job_code, newly: x.newly_eligible, c_star: x.new_c_star }))
};
console.log(JSON.stringify(results));
"""
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8", dir=str(ROOT_DIR)) as tf:
            tf.write(js_runner_code)
            temp_js_path = Path(tf.name)

        try:
            proc = subprocess.run(
                ["node", str(temp_js_path)],
                cwd=str(ROOT_DIR),
                capture_output=True,
                text=True,
                check=True,
            )
            js_out = json.loads(proc.stdout)
        finally:
            if temp_js_path.exists():
                temp_js_path.unlink()

        for sid in range(1, 11):
            py_res = run_dss_pipeline({"student_id": sid}, return_all_ranked=True)
            js_res = js_out[f"stu_{sid}"]

            self.assertEqual(py_res["filter_report"]["eligible_count"], js_res["eligible_count"], f"Lệch số việc ở SV #{sid}")
            self.assertEqual(py_res["ahp"]["weights_display"], js_res["weights"], f"Lệch trọng số AHP ở SV #{sid}")
            self.assertAlmostEqual(py_res["ahp"]["cr"], js_res["cr"], places=5)

            for py_job, js_job in zip(py_res["ranked_jobs"], js_res["jobs"]):
                self.assertEqual(py_job["job_code"], js_job["job_code"], f"Lệch thứ hạng TOPSIS ở SV #{sid}")
                self.assertEqual(py_job["topsis"]["rank"], js_job["rank"])
                self.assertEqual(py_job["topsis"]["saw_rank"], js_job["saw_rank"])
                self.assertAlmostEqual(py_job["topsis"]["c_star"], js_job["c_star"], places=5)
                self.assertAlmostEqual(py_job["topsis"]["saw_score"], js_job["saw_score"], places=5)
                self.assertEqual(py_job["evaluation"]["criteria_values"], js_job["cv"])

        py_wif = run_what_if_simulation({"student_id": 1, "added_skill_ids": [2, 15, 9]})
        js_wif = js_out["whatif_1"]
        self.assertEqual(py_wif["baseline_eligible_count"], js_wif["baseline_eligible_count"])
        self.assertEqual(py_wif["simulated_eligible_count"], js_wif["simulated_eligible_count"])
        self.assertEqual(py_wif["newly_eligible_count"], js_wif["newly_eligible_count"])
        for py_r, js_r in zip(py_wif["comparison"][:5], js_wif["top5_codes"]):
            self.assertEqual(py_r["job_code"], js_r["code"])
            self.assertEqual(py_r["newly_eligible"], js_r["newly"])
            self.assertAlmostEqual(py_r["new_c_star"], js_r["c_star"], places=4)


if __name__ == "__main__":
    unittest.main(verbosity=2)
