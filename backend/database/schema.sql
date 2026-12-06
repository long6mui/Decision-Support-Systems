-- =============================================================================
-- HỆ TRỢ GIÚP QUYẾT ĐỊNH (DSS): TRỢ GIÚP SINH VIÊN TỐT NGHIỆP TÌM VIỆC LÀM
-- Lược đồ Cơ sở dữ liệu Quan hệ Chuẩn 3NF (Phiên bản v2.0 - 4 Tiêu chí & Hành chính 2025)
-- Đại học Bách Khoa Hà Nội (HUST)
-- =============================================================================

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS dss_sessions;
DROP TABLE IF EXISTS student_skills;
DROP TABLE IF EXISTS student_profiles;
DROP TABLE IF EXISTS job_skills;
DROP TABLE IF EXISTS jobs;
DROP TABLE IF EXISTS ward_office_distances;
DROP TABLE IF EXISTS offices;
DROP TABLE IF EXISTS companies;
DROP TABLE IF EXISTS legacy_address_aliases;
DROP TABLE IF EXISTS wards;
DROP TABLE IF EXISTS provinces;
DROP TABLE IF EXISTS skills;
DROP TABLE IF EXISTS majors;
DROP TABLE IF EXISTS criteria;

-- 1. Bảng Tỉnh / Thành phố trực thuộc Trung ương (34 đơn vị theo Nghị quyết 202/2025/QH15)
CREATE TABLE provinces (
    code TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    region TEXT NOT NULL CHECK (region IN ('Bac', 'Trung', 'Nam')),
    is_major_hub INTEGER NOT NULL DEFAULT 0 CHECK (is_major_hub IN (0, 1)),
    center_lat REAL NOT NULL,
    center_lng REAL NOT NULL,
    merged_from TEXT NOT NULL
);

-- 2. Bảng Xã / Phường / Đặc khu (Mô hình chính quyền địa phương 2 cấp từ 01/07/2025)
CREATE TABLE wards (
    code TEXT PRIMARY KEY,
    province_code TEXT NOT NULL,
    name TEXT NOT NULL,
    unit_type TEXT NOT NULL CHECK (unit_type IN ('Phường', 'Xã', 'Đặc khu')),
    is_urban_core INTEGER NOT NULL DEFAULT 0 CHECK (is_urban_core IN (0, 1)),
    rep_lat REAL NOT NULL,
    rep_lng REAL NOT NULL,
    area_note TEXT,
    FOREIGN KEY (province_code) REFERENCES provinces(code) ON DELETE CASCADE
);

-- 3. Bảng Ánh xạ Địa chỉ cũ (Quận/Huyện/Phường cũ -> Xã/Phường mới, hỗ trợ quan hệ 1-nhiều)
CREATE TABLE legacy_address_aliases (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    legacy_keyword TEXT NOT NULL,
    province_code TEXT NOT NULL,
    ward_code TEXT NOT NULL,
    hint_note TEXT NOT NULL,
    FOREIGN KEY (province_code) REFERENCES provinces(code) ON DELETE CASCADE,
    FOREIGN KEY (ward_code) REFERENCES wards(code) ON DELETE CASCADE
);

-- 4. Bảng Ngành / Chương trình Đào tạo (Theo mã tuyển sinh chính thức của ĐHBK Hà Nội)
CREATE TABLE majors (
    code TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    school_faculty TEXT NOT NULL,
    domain_group TEXT NOT NULL CHECK (domain_group IN ('IT_HUST', 'AUTOMATION', 'OTHER')),
    description TEXT
);

-- 5. Bảng Danh mục Kỹ năng (Nhị phân Có/Không ở phía Sinh viên)
CREATE TABLE skills (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    category TEXT NOT NULL CHECK (category IN (
        'Programming',
        'Data_AI',
        'Web_Mobile',
        'System_DevOps',
        'Embedded_Hardware',
        'Business_Domain',
        'SoftSkill',
        'Language'
    )),
    description TEXT
);

-- 6. Bảng Doanh nghiệp Tuyển dụng
CREATE TABLE companies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    short_name TEXT NOT NULL UNIQUE,
    industry TEXT NOT NULL,
    size_tier TEXT NOT NULL CHECK (size_tier IN ('Startup', 'SME', 'Large', 'MNC', 'Enterprise')),
    rating REAL NOT NULL CHECK (rating >= 1.0 AND rating <= 5.0),
    website TEXT,
    description TEXT
);

-- 7. Bảng Văn phòng / Địa điểm Làm việc của Doanh nghiệp (1 Công ty có thể có nhiều Văn phòng)
CREATE TABLE offices (
    office_code TEXT PRIMARY KEY,
    company_id INTEGER NOT NULL,
    ward_code TEXT NOT NULL,
    office_name TEXT NOT NULL,
    street_address TEXT NOT NULL,
    latitude REAL NOT NULL,
    longitude REAL NOT NULL,
    FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
    FOREIGN KEY (ward_code) REFERENCES wards(code) ON DELETE RESTRICT
);

-- 8. Bảng Khoảng cách Một chiều Giả lập giữa Xã/Phường và Văn phòng (Haversine * 1.25)
CREATE TABLE ward_office_distances (
    ward_code TEXT NOT NULL,
    office_code TEXT NOT NULL,
    distance_km REAL NOT NULL CHECK (distance_km >= 0.0),
    PRIMARY KEY (ward_code, office_code),
    FOREIGN KEY (ward_code) REFERENCES wards(code) ON DELETE CASCADE,
    FOREIGN KEY (office_code) REFERENCES offices(office_code) ON DELETE CASCADE
);

-- 9. Bảng Tin Tuyển dụng Việc làm dành cho Sinh viên Tốt nghiệp
CREATE TABLE jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_code TEXT NOT NULL UNIQUE,
    company_id INTEGER NOT NULL,
    office_code TEXT NOT NULL,
    target_major_code TEXT,
    job_field TEXT NOT NULL CHECK (job_field IN ('IT', 'AUTOMATION', 'OTHER')),
    title TEXT NOT NULL,
    level TEXT NOT NULL CHECK (level IN ('Intern', 'Fresher', 'Junior', 'Management Trainee')),
    salary_min REAL NOT NULL CHECK (salary_min > 0),
    salary_max REAL NOT NULL CHECK (salary_max >= salary_min),
    min_gpa REAL NOT NULL DEFAULT 2.5 CHECK (min_gpa >= 0.0 AND min_gpa <= 4.0),
    min_english_tier INTEGER NOT NULL DEFAULT 3 CHECK (min_english_tier >= 1 AND min_english_tier <= 6),
    min_exp_months INTEGER NOT NULL DEFAULT 0 CHECK (min_exp_months >= 0),
    work_mode TEXT NOT NULL CHECK (work_mode IN ('Onsite', 'Hybrid', 'Remote')),
    slots INTEGER NOT NULL DEFAULT 3 CHECK (slots >= 1),
    description TEXT NOT NULL,
    benefits_summary TEXT NOT NULL,
    FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
    FOREIGN KEY (office_code) REFERENCES offices(office_code) ON DELETE RESTRICT,
    FOREIGN KEY (target_major_code) REFERENCES majors(code) ON DELETE SET NULL
);

-- 10. Bảng Liên kết Việc làm - Kỹ năng (Trọng số kỹ năng, không dùng bậc 1-5)
CREATE TABLE job_skills (
    job_id INTEGER NOT NULL,
    skill_id INTEGER NOT NULL,
    weight REAL NOT NULL DEFAULT 1.0 CHECK (weight > 0),
    is_mandatory INTEGER NOT NULL DEFAULT 0 CHECK (is_mandatory IN (0, 1)),
    PRIMARY KEY (job_id, skill_id),
    FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE CASCADE,
    FOREIGN KEY (skill_id) REFERENCES skills(id) ON DELETE CASCADE
);

-- 11. Bảng Hồ sơ Sinh viên (Lưu cả Hồ sơ mẫu và Hồ sơ do người dùng tạo mới)
CREATE TABLE student_profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_code TEXT,
    full_name TEXT NOT NULL,
    is_sample INTEGER NOT NULL DEFAULT 0 CHECK (is_sample IN (0, 1)),
    major_code TEXT NOT NULL,
    gpa REAL NOT NULL CHECK (gpa >= 0.0 AND gpa <= 4.0),
    english_tier INTEGER NOT NULL CHECK (english_tier >= 1 AND english_tier <= 6),
    english_cert TEXT,
    internship_months INTEGER NOT NULL DEFAULT 0 CHECK (internship_months >= 0),
    province_code TEXT NOT NULL DEFAULT 'HN',
    ward_code TEXT NOT NULL,
    street_address TEXT,
    min_expected_salary REAL NOT NULL DEFAULT 10.0 CHECK (min_expected_salary >= 0.0),
    max_radius_km REAL NOT NULL DEFAULT 25.0 CHECK (max_radius_km > 0.0 AND max_radius_km <= 50.0),
    preferred_work_mode TEXT NOT NULL DEFAULT 'Any' CHECK (preferred_work_mode IN ('Any', 'Onsite', 'Hybrid', 'Remote')),
    preferred_levels_json TEXT NOT NULL DEFAULT '["Intern","Fresher","Junior","Management Trainee"]',
    career_goal TEXT,
    persona_preset TEXT NOT NULL DEFAULT 'default_40_30_20_10',
    updated_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (major_code) REFERENCES majors(code) ON DELETE RESTRICT,
    FOREIGN KEY (province_code) REFERENCES provinces(code) ON DELETE RESTRICT,
    FOREIGN KEY (ward_code) REFERENCES wards(code) ON DELETE RESTRICT
);

-- 12. Bảng Liên kết Sinh viên - Kỹ năng (Nhị phân: Có bản ghi = Đã tích chọn Có)
CREATE TABLE student_skills (
    student_id INTEGER NOT NULL,
    skill_id INTEGER NOT NULL,
    PRIMARY KEY (student_id, skill_id),
    FOREIGN KEY (student_id) REFERENCES student_profiles(id) ON DELETE CASCADE,
    FOREIGN KEY (skill_id) REFERENCES skills(id) ON DELETE CASCADE
);

-- 13. Bảng Danh mục 4 Tiêu chí Quyết định (C1: Kỹ năng, C2: Lương, C3: Khoảng cách, C4: Hồ sơ)
CREATE TABLE criteria (
    code TEXT PRIMARY KEY,
    sort_order INTEGER NOT NULL UNIQUE,
    name TEXT NOT NULL,
    short_name TEXT NOT NULL,
    type TEXT NOT NULL CHECK (type IN ('BENEFIT', 'COST')),
    unit TEXT NOT NULL,
    default_weight REAL NOT NULL CHECK (default_weight > 0 AND default_weight <= 1.0),
    description TEXT NOT NULL,
    formula_note TEXT NOT NULL
);

-- 14. Bảng Lưu Lịch sử Phiên Tư vấn Quyết định (Bảo toàn cả phiên v1 6 tiêu chí và v2 4 tiêu chí)
CREATE TABLE dss_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    student_name TEXT NOT NULL,
    model_version TEXT NOT NULL DEFAULT 'v2_4criteria' CHECK (model_version IN ('v1_6criteria', 'v2_4criteria')),
    ahp_matrix_json TEXT NOT NULL,
    weights_json TEXT NOT NULL,
    lambda_max REAL NOT NULL,
    consistency_index REAL NOT NULL,
    consistency_ratio REAL NOT NULL,
    top_results_json TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (student_id) REFERENCES student_profiles(id) ON DELETE SET NULL
);

CREATE INDEX idx_wards_province ON wards(province_code);
CREATE INDEX idx_legacy_keyword ON legacy_address_aliases(legacy_keyword);
CREATE INDEX idx_offices_company ON offices(company_id);
CREATE INDEX idx_offices_ward ON offices(ward_code);
CREATE INDEX idx_jobs_office ON jobs(office_code);
CREATE INDEX idx_jobs_company ON jobs(company_id);
CREATE INDEX idx_jobs_field ON jobs(job_field);
CREATE INDEX idx_student_ward ON student_profiles(ward_code);
