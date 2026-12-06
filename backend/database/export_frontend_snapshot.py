# -*- coding: utf-8 -*-
"""
Xuất toàn bộ danh mục và dữ liệu chạy trực tiếp từ SQLite (dss_job_matching.db) sang:
1. backend/database/full_dataset_dump.json
2. frontend/src/data/db_snapshot.js (chứa danh mục cố định, khoảng cách tính sẵn và bộ hồ sơ mẫu phát hành)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Dict

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.database.seed_data import DB_PATH
from backend.main import get_bootstrap_data
from backend.services.dss_engine import get_db_connection, load_catalog_maps

DUMP_JSON_PATH = ROOT_DIR / "backend" / "database" / "full_dataset_dump.json"
FRONTEND_DATA_PATH = ROOT_DIR / "frontend" / "src" / "data" / "db_snapshot.js"


def export_all():
    boot = get_bootstrap_data()
    # Bộ dữ liệu phát hành tĩnh chỉ đóng gói các hồ sơ mẫu (is_sample = 1)
    boot["student_profiles"] = [s for s in boot["student_profiles"] if int(s.get("is_sample", 1)) == 1]

    conn = get_db_connection(DB_PATH)
    full_jobs, dist_map, _wards_map, _majors_map = load_catalog_maps(conn)
    conn.close()

    nested_distances: Dict[str, Dict[str, float]] = {}
    for (w_code, off_code), d_km in dist_map.items():
        nested_distances.setdefault(w_code, {})[off_code] = d_km

    full_bundle = {
        **boot,
        "jobs": full_jobs,
        "distances": nested_distances,
    }

    DUMP_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(DUMP_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(full_bundle, f, ensure_ascii=False, indent=2)

    FRONTEND_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    js_content = (
        "// Auto-generated from SQLite database (dss_job_matching.db - HUST CareerDSS v2.0)\n"
        "window.DSS_DB_SNAPSHOT = "
        + json.dumps(full_bundle, ensure_ascii=False)
        + ";\n"
    )
    with open(FRONTEND_DATA_PATH, "w", encoding="utf-8") as f:
        f.write(js_content)

    size_kb = FRONTEND_DATA_PATH.stat().st_size / 1024.0
    print(
        f"Exported v2.0 snapshot: {len(full_jobs)} jobs, {len(boot['wards'])} wards, "
        f"{len(boot['offices'])} offices, {len(dist_map)} distance pairs ({size_kb:.1f} KB)."
    )


if __name__ == "__main__":
    export_all()
