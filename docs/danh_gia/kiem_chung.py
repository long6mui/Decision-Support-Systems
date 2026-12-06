"""Kiểm chứng nhận xét; chỉ đọc ứng dụng/CSDL, ghi bằng chứng trong thư mục này.

Chạy từ thư mục dự án: python -B docs/danh_gia/kiem_chung.py
Không sửa thuật toán, dữ liệu, snapshot hoặc bộ kiểm thử của ứng dụng.
"""
from __future__ import annotations

import copy
import csv
import hashlib
import json
import sqlite3
import subprocess
import sys
import warnings
from pathlib import Path
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from backend.services import dss_engine as engine


def readonly_db(db_path=engine.DB_DEFAULT_PATH):
    conn = sqlite3.connect(Path(db_path).resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def independent_topsis(x, weights, kinds):
    x = np.asarray(x, dtype=float)
    w = np.asarray(weights, dtype=float)
    w = w / w.sum()
    norms = np.linalg.norm(x, axis=0)
    r = np.divide(x, norms, out=np.zeros_like(x), where=norms > 0)
    v = r * w
    benefit = np.array([kind == "BENEFIT" for kind in kinds])
    best = np.where(benefit, v.max(axis=0), v.min(axis=0))
    worst = np.where(benefit, v.min(axis=0), v.max(axis=0))
    dp = np.linalg.norm(v - best, axis=1)
    dm = np.linalg.norm(v - worst, axis=1)
    c = np.divide(dm, dp + dm, out=np.full(len(x), 0.5), where=dp + dm > 0)
    span = np.ptp(x, axis=0)
    saw_norm = np.divide(x - x.min(axis=0), span, out=np.ones_like(x), where=span > 0)
    for j, is_benefit in enumerate(benefit):
        if not is_benefit and span[j] > 0:
            saw_norm[:, j] = 1 - saw_norm[:, j]
    return {
        "weights": w.tolist(), "X": x.tolist(), "column_norms": norms.tolist(),
        "R": r.tolist(), "V": v.tolist(), "ideal_best": best.tolist(),
        "ideal_worst": worst.tolist(), "d_plus": dp.tolist(), "d_minus": dm.tolist(),
        "c_star": c.tolist(), "saw": (saw_norm @ w).tolist(),
        "order": np.argsort(-c, kind="stable").tolist(),
    }


def employer_violations(student, job):
    skill_map = {s["skill_id"]: s["proficiency_level"] for s in student["skills"]}
    reasons = []
    for sk in job["required_skills"]:
        if sk["is_mandatory"] and skill_map.get(sk["skill_id"], 0) < sk["required_level"]:
            reasons.append({"condition": "mandatory_skill", "skill": sk["skill_name"],
                            "actual": skill_map.get(sk["skill_id"], 0),
                            "required": sk["required_level"]})
    for source, target in [("gpa", "min_gpa"), ("english_tier", "min_english_tier"),
                           ("internship_months", "min_exp_months")]:
        if student[source] < job[target]:
            reasons.append({"condition": source, "actual": student[source], "required": job[target]})
    if job["work_mode"] != "Remote" and student["preferred_city"] != job["city"]:
        reasons.append({"condition": "city", "actual": job["city"], "required": student["preferred_city"]})
    return reasons


def capture_error(call):
    try:
        result = call()
        return {"accepted": True, "total_ranked": result.get("total_ranked"),
                "weights": result.get("topsis_matrices", {}).get("weights")}
    except Exception as exc:
        return {"accepted": False, "error": type(exc).__name__, "message": str(exc)}


def main():
    pdfs = list(ROOT.glob("B*.pdf"))
    source_paths = [ROOT / name for name in ["backend/services/dss_engine.py", "backend/database/schema.sql",
                    "frontend/src/dss_client_engine.js", "frontend/src/data/db_snapshot.js",
                    "backend/database/dss_job_matching.db"]] + pdfs
    evidence = {"review_date": "2026-11-14", "scope": "Review only; application is unchanged",
                "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                                  for p in source_paths}}
    with patch.object(engine, "get_db_connection", readonly_db):
        conn = readonly_db()
        tables = ["jobs", "companies", "skills", "majors", "student_profiles", "job_skills", "student_skills", "criteria"]
        evidence["counts"] = {t: conn.execute("SELECT COUNT(*) FROM " + t).fetchone()[0] for t in tables}
        evidence["criteria"] = [dict(r) for r in conn.execute("SELECT * FROM criteria ORDER BY id")]
        evidence["skill_dictionary"] = {str(r["id"]): r["name"] for r in conn.execute("SELECT id, name FROM skills")}
        evidence["foreign_keys"] = {t: [dict(r) for r in conn.execute("PRAGMA foreign_key_list(" + t + ")")]
                                    for t in tables + ["dss_sessions"]}
        all_jobs = engine.load_all_jobs_with_skills(conn)
        conn.close()
        codes = [c["code"] for c in evidence["criteria"]]
        kinds = [c["type"] for c in evidence["criteria"]]
        baselines, full_rankings, profile_audits, eligible_by_profile = {}, {}, [], {}
        for sid in range(1, 11):
            result = engine.run_dss_pipeline({"student_id": sid})
            baselines[sid] = result
            st = result["student"]
            skill_map = {s["skill_id"]: s["proficiency_level"] for s in st["skills"]}
            pool, _ = engine.filter_and_evaluate_jobs(all_jobs, st, skill_map, {})
            full = engine.run_topsis(pool, result["ahp"]["weights"], kinds, codes)["ranked_jobs"]
            full_rankings[sid] = full
            eligible = [j for j in pool if j["constraint_check"]["all_strict_passed"]
                        and not employer_violations(st, j)]
            eligible_by_profile[sid] = eligible
            top30_failures = [{"job_code": j["job_code"], "rank": j["topsis"]["rank"],
                               "violations": employer_violations(st, j)} for j in result["ranked_jobs"]
                              if employer_violations(st, j)]
            profile_audits.append({"student_id": sid, "active_preset": st["persona_preset"],
                                  "current_pool": result["total_ranked"], "eligible_under_proposed_policy": len(eligible),
                                  "eligible_job_codes": [j["job_code"] for j in eligible],
                                  "top30_employer_violations": top30_failures})
        evidence["profiles"] = profile_audits
        evidence["profile2_top1"] = {"job_code": baselines[2]["ranked_jobs"][0]["job_code"],
                                   "violations": employer_violations(baselines[2]["student"], baselines[2]["ranked_jobs"][0])}

        # Tái tính độc lập ví dụ 4 tiêu chí trong PDF, không dùng hàm của ứng dụng.
        original_x = [[15, .90, 12, 1], [18, .75, 20, .75], [13, .98, 7, .75],
                      [22, .55, 25, .25], [16, .85, 10, 1], [14, .80, 5, .50]]
        reciprocal_x = copy.deepcopy(original_x)
        for row in reciprocal_x:
            row[2] = 1 / row[2]
        pdf_demo = independent_topsis(reciprocal_x, [.30, .40, .20, .10], ["BENEFIT"] * 4)
        pdf_sensitivity = independent_topsis(reciprocal_x, [.20, .55, .15, .10], ["BENEFIT"] * 4)
        raw_cost = independent_topsis(original_x, [.30, .40, .20, .10], ["BENEFIT", "BENEFIT", "COST", "BENEFIT"])
        assert np.allclose(pdf_demo["c_star"], [.472, .339, .595, .311, .499, .625], atol=.0005, rtol=0)
        assert pdf_sensitivity["order"][0] == 2
        evidence["pdf_4criteria"] = {"reciprocal": pdf_demo, "sensitivity": pdf_sensitivity,
                                     "raw_cost_variant": raw_cost}

        # Ví dụ thay thế: giữ nguyên công thức C1..C6, áp dụng thêm điều kiện bắt buộc đã thống nhất.
        st = baselines[2]["student"]
        jobs = sorted(eligible_by_profile[2], key=lambda j: j["id"])
        w = baselines[2]["ahp"]["weights"]
        x = [[j["evaluation"]["criteria_values"][c] for c in codes] for j in jobs]
        independent = independent_topsis(x, w, kinds)
        app = engine.run_topsis(jobs, w, kinds, codes)
        app_map = {j["id"]: j for j in app["ranked_jobs"]}
        assert len(jobs) == 6
        assert max(abs(independent["c_star"][i] - app_map[j["id"]]["topsis"]["c_star"])
                   for i, j in enumerate(jobs)) <= .0000051
        example = {"label": "Proposed hard-filter example; not the current application ranking",
                   "student_id": 2, "profile": {k: st[k] for k in ["major_code", "gpa", "english_tier",
                    "internship_months", "min_expected_salary", "preferred_city", "max_distance_km",
                    "preferred_work_mode", "persona_preset"]}, "student_skills": st["skills"],
                   "ahp": baselines[2]["ahp"], "input_ahp_matrix": engine.AHP_PRESETS["income_focused"]["matrix"],
                   "calculations": independent,
                   "jobs": [{"id": j["id"], "job_code": j["job_code"], "title": j["title"],
                             "company": j["company_short"], "evaluation": j["evaluation"]} for j in jobs]}
        for i, job in enumerate(jobs):
            example["jobs"][i]["rank"] = independent["order"].index(i) + 1
        example["growth_weight_scenario"] = independent_topsis(x, engine.calculate_ahp(
            engine.AHP_PRESETS["growth_focused"]["matrix"])["weights"], kinds)
        evidence["six_criteria_example"] = example

        high_salary = engine.run_dss_pipeline({"student_id": 1, "constraints": {"min_expected_salary": 1000}})
        evidence["impossible_salary"] = {"filter_report": high_salary["filter_report"],
                                        "job_codes": [j["job_code"] for j in high_salary["ranked_jobs"]]}
        bad = [[1, 7, .125, 2, 3, 3], [1/7, 1, 6, 2, 2, 2], [8, 1/6, 1, 2, 2, 2],
               [.5, .5, .5, 1, 1, 1], [1/3, .5, .5, 1, 1, 1], [1/3, .5, .5, 1, 1, 1]]
        inconsistent = engine.run_dss_pipeline({"student_id": 1, "ahp_matrix": bad})
        evidence["inconsistent_ahp"] = {"cr": inconsistent["ahp"]["cr"],
                                         "total_ranked": inconsistent["total_ranked"]}
        evidence["weight_validation"] = {name: capture_error(lambda values=values: engine.run_dss_pipeline(
            {"student_id": 1, "direct_weights": values})) for name, values in {
                "negative": [-1, 1, 1, 1, 1, 1], "all_zero": [0] * 6,
                "wrong_length": [1] * 4, "not_finite": [float("nan"), 1, 1, 1, 1, 1]}.items()}
        sim = engine.run_what_if_simulation({"student_id": 1, "added_skills": [
            {"skill_id": sid, "proficiency_level": 5} for sid in range(1, 66)]})
        old = next(j for j in full_rankings[1] if j["id"] == 12)
        displayed = next(j for j in sim["comparison"] if j["job_id"] == 12)
        evidence["whatif_truncated_baseline"] = {
            "actual_baseline": {"rank": old["topsis"]["rank"], "c_star": old["topsis"]["c_star"],
                                "C1": old["evaluation"]["criteria_values"]["C1"],
                                "C2": old["evaluation"]["criteria_values"]["C2"]}, "displayed": displayed}

        # Trường hợp suy biến; giữ đủ thông tin việc làm để kiểm tra cả bước diễn giải.
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            single = engine.run_topsis(jobs[:1], w, kinds, codes)
            identical = engine.run_topsis([copy.deepcopy(jobs[0]), copy.deepcopy(jobs[0])], w, kinds, codes)
            zero_column = copy.deepcopy(jobs[:2])
            for j in zero_column:
                j["evaluation"]["criteria_values"]["C6"] = 0
            zero_result = engine.run_topsis(zero_column, w, kinds, codes)
        evidence["degenerate_cases"] = {
            "single_c": single["ranked_jobs"][0]["topsis"]["c_star"],
            "identical_c": [j["topsis"]["c_star"] for j in identical["ranked_jobs"]],
            "zero_column_finite": all(np.isfinite(j["topsis"]["c_star"]) for j in zero_result["ranked_jobs"]),
            "warnings": [str(warning.message) for warning in caught]}
        with patch.object(engine, "load_all_jobs_with_skills", return_value=[]):
            evidence["empty_pipeline"] = capture_error(lambda: engine.run_dss_pipeline({"student_id": 1}))
            evidence["empty_whatif"] = capture_error(lambda: engine.run_what_if_simulation({"student_id": 1}))
        evidence["ahp_presets"] = {key: engine.calculate_ahp(preset["matrix"])
                                    for key, preset in engine.AHP_PRESETS.items()}

    # So sánh trực tiếp hai bộ máy; VM không khởi động trình duyệt hoặc máy chủ.
    js = r"""
const fs=require('fs'),vm=require('vm');global.window={};
vm.runInThisContext(fs.readFileSync('frontend/src/data/db_snapshot.js','utf8'));
vm.runInThisContext(fs.readFileSync('frontend/src/dss_client_engine.js','utf8'));
const s=window.DSS_DB_SNAPSHOT,e=window.DSSClientEngine,profiles=[];
for(let id=1;id<=10;id++){const r=e.runPipelineLocal(s,{student_id:id});profiles.push({id,total:r.total_ranked,
jobs:r.ranked_jobs.map(j=>({id:j.id,c:j.topsis.c_star,criteria:j.evaluation.criteria_values}))});}
console.log(JSON.stringify({profiles,zeroPair:e.calculateAHP([[1,0],[0,1]],['C1','C2']),
counts:{jobs:s.jobs.length,companies:s.companies.length,skills:s.skills.length,student_profiles:s.student_profiles.length}}));
"""
    node = subprocess.run(["node", "-e", js], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True)
    local = json.loads(node.stdout)
    parity = []
    for profile in local["profiles"]:
        py = baselines[profile["id"]]
        local_map = {j["id"]: j for j in profile["jobs"]}
        deviations = []
        for j in py["ranked_jobs"]:
            for c, value in j["evaluation"]["criteria_values"].items():
                other = local_map[j["id"]]["criteria"][c]
                if abs(value - other) > 1e-9:
                    deviations.append({"job": j["job_code"], "criterion": c, "python": value, "javascript": other})
        parity.append({"student_id": profile["id"], "same_top30_order": [j["id"] for j in py["ranked_jobs"]]
                       == [j["id"] for j in profile["jobs"]],
                       "same_pool_size": py["total_ranked"] == profile["total"], "component_differences": deviations,
                       "max_c_star_difference": max(abs(j["topsis"]["c_star"] - local_map[j["id"]]["c"])
                                                   for j in py["ranked_jobs"])})
    evidence["python_javascript"] = {"profiles": parity, "snapshot_counts": local["counts"],
        "zero_pair_python": engine.calculate_ahp([[1, 0], [0, 1]], ["C1", "C2"]),
        "zero_pair_javascript": local["zeroPair"]}

    tests = subprocess.run([sys.executable, "-B", "backend/tests/test_dss_engine.py"], cwd=ROOT,
                           capture_output=True, text=True, encoding="utf-8")
    evidence["existing_tests"] = {"returncode": tests.returncode, "output": tests.stdout + tests.stderr}
    if tests.returncode:
        raise RuntimeError(evidence["existing_tests"]["output"])
    # Cho phép phát hiện thay đổi bất ngờ trong quá trình kiểm tra.
    assert all(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest
               for name, digest in evidence["source_sha256"].items())
    (OUT / "bang_chung.json").write_text(json.dumps(evidence, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
    calc = evidence["six_criteria_example"]["calculations"]
    with (OUT / "vi_du_6_tieu_chi.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["job_code", "rank", *codes, "D_plus", "D_minus", "C_star", "SAW"])
        for i in calc["order"]:
            writer.writerow([example["jobs"][i]["job_code"], example["jobs"][i]["rank"], *calc["X"][i],
                             calc["d_plus"][i], calc["d_minus"][i], calc["c_star"][i], calc["saw"][i]])
    print(json.dumps({"evidence": str(OUT / "bang_chung.json"), "existing_tests": "4 passed",
        "eligible_counts": [p["eligible_under_proposed_policy"] for p in profile_audits],
        "example": [{"job": example["jobs"][i]["job_code"], "C": round(calc["c_star"][i], 6)}
                    for i in calc["order"]], "whatif_actual": evidence["whatif_truncated_baseline"]["actual_baseline"],
        "empty_whatif": evidence["empty_whatif"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
