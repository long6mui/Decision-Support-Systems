# HỆ TRỢ GIÚP QUYẾT ĐỊNH TÌM VIỆC LÀM CHO SINH VIÊN TỐT NGHIỆP (HUST CareerDSS v2.0)

**ĐẠI HỌC BÁCH KHOA HÀ NỘI — BÁO CÁO CHI TIẾT HỌC PHẦN: HỆ TRỢ GIÚP QUYẾT ĐỊNH (DECISION SUPPORT SYSTEMS)**

*Mô hình 4 Tiêu chí Độc lập (Kỹ năng - Lương - Khoảng cách - Hồ sơ) • Tích hợp AHP 4×4, TOPSIS, Đối chứng SAW, Địa giới Hành chính 2025 & Mô phỏng What-If*

---


## CHƯƠNG 1. GIỚI THIỆU DỰ ÁN & LUỒNG XỬ LÝ HỆ TRỢ GIÚP QUYẾT ĐỊNH


### 1.1. Đặt vấn đề và Mục tiêu Dự án

Sinh viên mới tốt nghiệp đứng trước bài toán ra quyết định bán cấu trúc (Semi-structured Decision Problem) và đa tiêu chí (MCDM): cần lựa chọn vị trí ứng tuyển tối ưu giữa hàng trăm tin tuyển dụng có yêu cầu kỹ năng, mức lương, vị trí văn phòng, hình thức làm việc (Onsite / Hybrid / Remote) và điều kiện học vấn khác nhau. Hệ thống HUST CareerDSS v2.0 được thiết kế nhằm:

- Cho phép sinh viên tự tạo mới, lưu trữ và cập nhật hồ sơ cá nhân của mình (song song với bộ hồ sơ mẫu tham khảo), chọn địa chỉ hành chính 2 cấp hiện hành của Việt Nam (mặc định Thành phố Hà Nội, hỗ trợ tra cứu từ quận/huyện và phường cũ sang xã/phường mới).
- Đơn giản hóa việc khai báo kỹ năng sang tích chọn nhị phân Có / Không (Checkbox) giúp giảm thao tác chủ quan và minh bạch hóa điểm độ khớp kỹ năng.
- Chuẩn hóa mô hình đánh giá về 4 tiêu chí cốt lõi độc lập: C1 (Kỹ năng), C2 (Lương), C3 (Khoảng cách), C4 (Hồ sơ: 0,20×Ngoại ngữ + 0,25×Kinh nghiệm + 0,15×GPA + 0,40×Ngành).
- Kết hợp phương pháp phân tích thứ bậc AHP 4×4 (trọng số mặc định 40% / 30% / 20% / 10%, kiểm định tỷ số nhất quán CR < 0,10) với phương pháp xếp hạng TOPSIS, đối chiếu song song với SAW và phân tích độ nhạy What-If.


### 1.2. Kiến trúc và Luồng Xử lý của Hệ thống


```mermaid
flowchart LR
    A["1. Hồ sơ Sinh viên<br/>(Tạo mới / Hồ sơ mẫu,<br/>Địa chỉ 2 cấp 2025, Kỹ năng Có/Không)"] --> B["2. Tra cứu Khoảng cách<br/>(ward_code, office_code)<br/>Haversine × 1,25"]
    B --> C["3. Lọc Điều kiện Tuyển dụng<br/>(<= 50 km cho Onsite/Hybrid,<br/>> 50 km chỉ xét Remote,<br/>Đủ KN bắt buộc, GPA, NN, KN, Lương)"]
    D["4. Ma trận AHP 4×4<br/>(Mặc định 40/30/20/10,<br/>Kiểm tra CR < 0,10)"] --> E["5. Xếp hạng TOPSIS & SAW<br/>trên 4 Tiêu chí C1..C4"]
    C --> E
    E --> F["6. Bảng Xếp hạng, Giải thích,<br/>Lý do loại & Mô phỏng What-If<br/>(Nhãn Mới đủ điều kiện)"]
```


## CHƯƠNG 2. THIẾT KẾ CƠ SỞ DỮ LIỆU CHUẨN 3NF, SƠ ĐỒ ERD & TỪ ĐIỂN DỮ LIỆU


### 2.1. Cấu trúc Chuẩn hóa 3NF và Sơ đồ Quan hệ Thực thể (ERD)

Cơ sở dữ liệu SQLite (backend/database/dss_job_matching.db) được chuẩn hóa ở dạng chuẩn 3NF gồm 14 bảng. Điểm nhấn thiết kế quan trọng là tách thực thể Văn phòng (offices) khỏi Doanh nghiệp (companies) theo chuỗi quan hệ companies (1) -> offices (N) -> jobs (N), đồng thời lưu khoảng cách một chiều giả lập theo khóa ghép (ward_code, office_code) trong bảng ward_office_distances. Các quan hệ nhiều-nhiều Sinh viên - Kỹ năng (student_skills) và Việc làm - Kỹ năng (job_skills) được biểu diễn bằng bảng liên kết có khóa chính ghép chuẩn mực.


```mermaid
erDiagram
    PROVINCES ||--o{ WARDS : "bao gồm (1-N)"
    PROVINCES ||--o{ LEGACY_ADDRESS_ALIASES : "thuộc tỉnh (1-N)"
    WARDS ||--o{ LEGACY_ADDRESS_ALIASES : "ánh xạ tới (1-N)"
    WARDS ||--o{ OFFICES : "đặt văn phòng (1-N)"
    WARDS ||--o{ STUDENT_PROFILES : "cư trú (1-N)"
    PROVINCES ||--o{ STUDENT_PROFILES : "tỉnh cư trú (1-N)"
    WARDS ||--o{ WARD_OFFICE_DISTANCES : "từ xã/phường (1-N)"
    OFFICES ||--o{ WARD_OFFICE_DISTANCES : "đến văn phòng (1-N)"
    COMPANIES ||--|{ OFFICES : "sở hữu (1-N)"
    COMPANIES ||--o{ JOBS : "đăng tuyển (1-N)"
    OFFICES ||--o{ JOBS : "làm việc tại (1-N)"
    MAJORS ||--o{ JOBS : "định hướng ngành (1-N)"
    MAJORS ||--o{ STUDENT_PROFILES : "theo học (1-N)"
    JOBS ||--o{ JOB_SKILLS : "yêu cầu (1-N)"
    SKILLS ||--o{ JOB_SKILLS : "tham chiếu (1-N)"
    STUDENT_PROFILES ||--o{ STUDENT_SKILLS : "đã tích có (1-N)"
    SKILLS ||--o{ STUDENT_SKILLS : "tham chiếu (1-N)"
    STUDENT_PROFILES ||--o{ DSS_SESSIONS : "lịch sử phiên (1-N)"
```


### 2.2. Tổng quan Quy mô Dữ liệu trong 14 Bảng SQLite


| STT | Tên Bảng (SQL) | Số Bản ghi | Vai trò trong Hệ thống |
| --- | --- | --- | --- |
| 1 | provinces | 34 dòng | Danh mục 34 Tỉnh/Thành phố trực thuộc Trung ương (Nghị quyết 202/2025/QH15). |
| 2 | wards | 197 dòng | Danh mục Xã/Phường/Đặc khu theo mô hình chính quyền 2 cấp (gồm đủ 126 xã/phường mới của Hà Nội, TP.HCM và các tỉnh). |
| 3 | legacy_address_aliases | 29 dòng | Bảng ánh xạ tên Quận/Huyện/Phường cũ sang Xã/Phường mới (hỗ trợ 1 tên cũ -> nhiều phường mới để xác nhận). |
| 4 | majors | 13 dòng | Danh mục chương trình đào tạo chính thức của ĐHBK Hà Nội (IT1, IT2, IT-E10, IT-E6, IT-E7, IT-E15, EE2, ET1, ME1, EM2...). |
| 5 | skills | 65 dòng | Danh mục 65 kỹ năng chuyên môn, công cụ, kỹ năng mềm và ngoại ngữ. |
| 6 | companies | 25 dòng | Danh mục 25 doanh nghiệp tuyển dụng lớn trong và ngoài nước. |
| 7 | offices | 36 dòng | Danh mục 36 văn phòng làm việc cụ thể tại Hà Nội và TP. Hồ Chí Minh (1 doanh nghiệp có thể có nhiều văn phòng). |
| 8 | ward_office_distances | 7092 dòng | Bảng lưu khoảng cách một chiều giả lập (Haversine * 1.25, chưa làm tròn) theo khóa ghép (ward_code, office_code). |
| 9 | jobs | 111 dòng | Danh mục tin tuyển dụng việc làm gắn với văn phòng cụ thể, lĩnh vực (IT / AUTOMATION / OTHER) và điều kiện tối thiểu. |
| 10 | job_skills | 586 dòng | Bảng liên kết nhiều-nhiều giữa việc làm và kỹ năng yêu cầu (trọng số bắt buộc = 2.0, ưu tiên = 1.0). |
| 11 | student_profiles | 10 dòng | Bảng lưu hồ sơ sinh viên (bao gồm cả hồ sơ mẫu is_sample=1 và hồ sơ người dùng tạo mới is_sample=0). |
| 12 | student_skills | 93 dòng | Bảng liên kết nhiều-nhiều lưu các kỹ năng mà sinh viên đã tích chọn Có (trạng thái nhị phân). |
| 13 | criteria | 4 dòng | Danh mục 4 tiêu chí đánh giá C1 (Kỹ năng), C2 (Lương), C3 (Khoảng cách), C4 (Hồ sơ). |
| 14 | dss_sessions | 38 dòng | Bảng lưu lịch sử các phiên tư vấn quyết định, gắn nhãn phiên bản mô hình (v1_6criteria / v2_4criteria). |


### 2.3. Từ điển Dữ liệu Chi tiết (Đối chiếu trực tiếp từ SQL Schema)


#### Bảng 2.1: provinces (34 bản ghi) — Danh mục 34 Tỉnh/Thành phố trực thuộc Trung ương (Nghị quyết 202/2025/QH15).


| Tên cột | Kiểu dữ liệu | Ràng buộc Rỗng | Khóa (PK / FK) | Giá trị mặc định |
| --- | --- | --- | --- | --- |
| code | TEXT | NOT NULL | PK (#1) | — |
| name | TEXT | NOT NULL | — | — |
| region | TEXT | NOT NULL | — | — |
| is_major_hub | INTEGER | NOT NULL | — | 0 |
| center_lat | REAL | NOT NULL | — | — |
| center_lng | REAL | NOT NULL | — | — |
| merged_from | TEXT | NOT NULL | — | — |


#### Bảng 2.2: wards (197 bản ghi) — Danh mục Xã/Phường/Đặc khu theo mô hình chính quyền 2 cấp (gồm đủ 126 xã/phường mới của Hà Nội, TP.HCM và các tỉnh).


| Tên cột | Kiểu dữ liệu | Ràng buộc Rỗng | Khóa (PK / FK) | Giá trị mặc định |
| --- | --- | --- | --- | --- |
| code | TEXT | NOT NULL | PK (#1) | — |
| province_code | TEXT | NOT NULL | -> provinces.code | — |
| name | TEXT | NOT NULL | — | — |
| unit_type | TEXT | NOT NULL | — | — |
| is_urban_core | INTEGER | NOT NULL | — | 0 |
| rep_lat | REAL | NOT NULL | — | — |
| rep_lng | REAL | NOT NULL | — | — |
| area_note | TEXT | NULLABLE | — | — |


#### Bảng 2.3: legacy_address_aliases (29 bản ghi) — Bảng ánh xạ tên Quận/Huyện/Phường cũ sang Xã/Phường mới (hỗ trợ 1 tên cũ -> nhiều phường mới để xác nhận).


| Tên cột | Kiểu dữ liệu | Ràng buộc Rỗng | Khóa (PK / FK) | Giá trị mặc định |
| --- | --- | --- | --- | --- |
| id | INTEGER | NOT NULL | PK (#1) | — |
| legacy_keyword | TEXT | NOT NULL | — | — |
| province_code | TEXT | NOT NULL | -> provinces.code | — |
| ward_code | TEXT | NOT NULL | -> wards.code | — |
| hint_note | TEXT | NOT NULL | — | — |


#### Bảng 2.4: majors (13 bản ghi) — Danh mục chương trình đào tạo chính thức của ĐHBK Hà Nội (IT1, IT2, IT-E10, IT-E6, IT-E7, IT-E15, EE2, ET1, ME1, EM2...).


| Tên cột | Kiểu dữ liệu | Ràng buộc Rỗng | Khóa (PK / FK) | Giá trị mặc định |
| --- | --- | --- | --- | --- |
| code | TEXT | NOT NULL | PK (#1) | — |
| name | TEXT | NOT NULL | — | — |
| school_faculty | TEXT | NOT NULL | — | — |
| domain_group | TEXT | NOT NULL | — | — |
| description | TEXT | NULLABLE | — | — |


#### Bảng 2.5: skills (65 bản ghi) — Danh mục 65 kỹ năng chuyên môn, công cụ, kỹ năng mềm và ngoại ngữ.


| Tên cột | Kiểu dữ liệu | Ràng buộc Rỗng | Khóa (PK / FK) | Giá trị mặc định |
| --- | --- | --- | --- | --- |
| id | INTEGER | NOT NULL | PK (#1) | — |
| name | TEXT | NOT NULL | — | — |
| category | TEXT | NOT NULL | — | — |
| description | TEXT | NULLABLE | — | — |


#### Bảng 2.6: companies (25 bản ghi) — Danh mục 25 doanh nghiệp tuyển dụng lớn trong và ngoài nước.


| Tên cột | Kiểu dữ liệu | Ràng buộc Rỗng | Khóa (PK / FK) | Giá trị mặc định |
| --- | --- | --- | --- | --- |
| id | INTEGER | NOT NULL | PK (#1) | — |
| name | TEXT | NOT NULL | — | — |
| short_name | TEXT | NOT NULL | — | — |
| industry | TEXT | NOT NULL | — | — |
| size_tier | TEXT | NOT NULL | — | — |
| rating | REAL | NOT NULL | — | — |
| website | TEXT | NULLABLE | — | — |
| description | TEXT | NULLABLE | — | — |


#### Bảng 2.7: offices (36 bản ghi) — Danh mục 36 văn phòng làm việc cụ thể tại Hà Nội và TP. Hồ Chí Minh (1 doanh nghiệp có thể có nhiều văn phòng).


| Tên cột | Kiểu dữ liệu | Ràng buộc Rỗng | Khóa (PK / FK) | Giá trị mặc định |
| --- | --- | --- | --- | --- |
| office_code | TEXT | NOT NULL | PK (#1) | — |
| company_id | INTEGER | NOT NULL | -> companies.id | — |
| ward_code | TEXT | NOT NULL | -> wards.code | — |
| office_name | TEXT | NOT NULL | — | — |
| street_address | TEXT | NOT NULL | — | — |
| latitude | REAL | NOT NULL | — | — |
| longitude | REAL | NOT NULL | — | — |


#### Bảng 2.8: ward_office_distances (7092 bản ghi) — Bảng lưu khoảng cách một chiều giả lập (Haversine * 1.25, chưa làm tròn) theo khóa ghép (ward_code, office_code).


| Tên cột | Kiểu dữ liệu | Ràng buộc Rỗng | Khóa (PK / FK) | Giá trị mặc định |
| --- | --- | --- | --- | --- |
| ward_code | TEXT | NOT NULL | PK (#1), -> wards.code | — |
| office_code | TEXT | NOT NULL | PK (#2), -> offices.office_code | — |
| distance_km | REAL | NOT NULL | — | — |


#### Bảng 2.9: jobs (111 bản ghi) — Danh mục tin tuyển dụng việc làm gắn với văn phòng cụ thể, lĩnh vực (IT / AUTOMATION / OTHER) và điều kiện tối thiểu.


| Tên cột | Kiểu dữ liệu | Ràng buộc Rỗng | Khóa (PK / FK) | Giá trị mặc định |
| --- | --- | --- | --- | --- |
| id | INTEGER | NOT NULL | PK (#1) | — |
| job_code | TEXT | NOT NULL | — | — |
| company_id | INTEGER | NOT NULL | -> companies.id | — |
| office_code | TEXT | NOT NULL | -> offices.office_code | — |
| target_major_code | TEXT | NULLABLE | -> majors.code | — |
| job_field | TEXT | NOT NULL | — | — |
| title | TEXT | NOT NULL | — | — |
| level | TEXT | NOT NULL | — | — |
| salary_min | REAL | NOT NULL | — | — |
| salary_max | REAL | NOT NULL | — | — |
| min_gpa | REAL | NOT NULL | — | 2.5 |
| min_english_tier | INTEGER | NOT NULL | — | 3 |
| min_exp_months | INTEGER | NOT NULL | — | 0 |
| work_mode | TEXT | NOT NULL | — | — |
| slots | INTEGER | NOT NULL | — | 3 |
| description | TEXT | NOT NULL | — | — |
| benefits_summary | TEXT | NOT NULL | — | — |


#### Bảng 2.10: job_skills (586 bản ghi) — Bảng liên kết nhiều-nhiều giữa việc làm và kỹ năng yêu cầu (trọng số bắt buộc = 2.0, ưu tiên = 1.0).


| Tên cột | Kiểu dữ liệu | Ràng buộc Rỗng | Khóa (PK / FK) | Giá trị mặc định |
| --- | --- | --- | --- | --- |
| job_id | INTEGER | NOT NULL | PK (#1), -> jobs.id | — |
| skill_id | INTEGER | NOT NULL | PK (#2), -> skills.id | — |
| weight | REAL | NOT NULL | — | 1.0 |
| is_mandatory | INTEGER | NOT NULL | — | 0 |


#### Bảng 2.11: student_profiles (10 bản ghi) — Bảng lưu hồ sơ sinh viên (bao gồm cả hồ sơ mẫu is_sample=1 và hồ sơ người dùng tạo mới is_sample=0).


| Tên cột | Kiểu dữ liệu | Ràng buộc Rỗng | Khóa (PK / FK) | Giá trị mặc định |
| --- | --- | --- | --- | --- |
| id | INTEGER | NOT NULL | PK (#1) | — |
| student_code | TEXT | NULLABLE | — | — |
| full_name | TEXT | NOT NULL | — | — |
| is_sample | INTEGER | NOT NULL | — | 0 |
| major_code | TEXT | NOT NULL | -> majors.code | — |
| gpa | REAL | NOT NULL | — | — |
| english_tier | INTEGER | NOT NULL | — | — |
| english_cert | TEXT | NULLABLE | — | — |
| internship_months | INTEGER | NOT NULL | — | 0 |
| province_code | TEXT | NOT NULL | -> provinces.code | 'HN' |
| ward_code | TEXT | NOT NULL | -> wards.code | — |
| street_address | TEXT | NULLABLE | — | — |
| min_expected_salary | REAL | NOT NULL | — | 10.0 |
| max_radius_km | REAL | NOT NULL | — | 25.0 |
| preferred_work_mode | TEXT | NOT NULL | — | 'Any' |
| preferred_levels_json | TEXT | NOT NULL | — | '["Intern","Fresher","Junior","Management Trainee"]' |
| career_goal | TEXT | NULLABLE | — | — |
| persona_preset | TEXT | NOT NULL | — | 'default_40_30_20_10' |
| updated_at | TEXT | NOT NULL | — | datetime('now', 'localtime') |


#### Bảng 2.12: student_skills (93 bản ghi) — Bảng liên kết nhiều-nhiều lưu các kỹ năng mà sinh viên đã tích chọn Có (trạng thái nhị phân).


| Tên cột | Kiểu dữ liệu | Ràng buộc Rỗng | Khóa (PK / FK) | Giá trị mặc định |
| --- | --- | --- | --- | --- |
| student_id | INTEGER | NOT NULL | PK (#1), -> student_profiles.id | — |
| skill_id | INTEGER | NOT NULL | PK (#2), -> skills.id | — |


#### Bảng 2.13: criteria (4 bản ghi) — Danh mục 4 tiêu chí đánh giá C1 (Kỹ năng), C2 (Lương), C3 (Khoảng cách), C4 (Hồ sơ).


| Tên cột | Kiểu dữ liệu | Ràng buộc Rỗng | Khóa (PK / FK) | Giá trị mặc định |
| --- | --- | --- | --- | --- |
| code | TEXT | NOT NULL | PK (#1) | — |
| sort_order | INTEGER | NOT NULL | — | — |
| name | TEXT | NOT NULL | — | — |
| short_name | TEXT | NOT NULL | — | — |
| type | TEXT | NOT NULL | — | — |
| unit | TEXT | NOT NULL | — | — |
| default_weight | REAL | NOT NULL | — | — |
| description | TEXT | NOT NULL | — | — |
| formula_note | TEXT | NOT NULL | — | — |


#### Bảng 2.14: dss_sessions (38 bản ghi) — Bảng lưu lịch sử các phiên tư vấn quyết định, gắn nhãn phiên bản mô hình (v1_6criteria / v2_4criteria).


| Tên cột | Kiểu dữ liệu | Ràng buộc Rỗng | Khóa (PK / FK) | Giá trị mặc định |
| --- | --- | --- | --- | --- |
| id | INTEGER | NOT NULL | PK (#1) | — |
| student_id | INTEGER | NULLABLE | -> student_profiles.id | — |
| student_name | TEXT | NOT NULL | — | — |
| model_version | TEXT | NOT NULL | — | 'v2_4criteria' |
| ahp_matrix_json | TEXT | NOT NULL | — | — |
| weights_json | TEXT | NOT NULL | — | — |
| lambda_max | REAL | NOT NULL | — | — |
| consistency_index | REAL | NOT NULL | — | — |
| consistency_ratio | REAL | NOT NULL | — | — |
| top_results_json | TEXT | NOT NULL | — | — |
| created_at | TEXT | NOT NULL | — | datetime('now', 'localtime') |


### 2.4. Nguồn Dữ liệu Tham chiếu và Giả định Mô phỏng Địa lý

- Danh mục hành chính năm 2025: Áp dụng mô hình chính quyền địa phương 2 cấp (Tỉnh/Thành phố -> Xã/Phường/Đặc khu, kết thúc hoạt động cấp quận/huyện từ 01/07/2025) theo Nghị quyết 202/2025/QH15 (34 tỉnh/thành phố), Nghị quyết 1656/NQ-UBTVQH15 (126 xã/phường mới của Hà Nội) và Quyết định 19/2025/QĐ-TTg.
- Cơ chế tra cứu địa chỉ cũ 1–nhiều: Nhiều phường cũ khi sắp xếp lại được chia vào nhiều phường mới (ví dụ khu vực phường Ngã Tư Sở cũ thuộc quận Đống Đa cũ được phân bổ về Phường Kim Liên [khu vực 319 Tây Sơn], Phường Đống Đa và Phường Khương Đình). Bảng legacy_address_aliases cho phép tìm theo tên cũ và hiển thị các phương án mới để sinh viên xác nhận.
- Mã chương trình đào tạo chính thức của ĐHBK Hà Nội: Sử dụng đúng mã tuyển sinh của Trường CNTT & Truyền thông SoICT (IT1, IT2, IT-E10, IT-E6, IT-E7, IT-E15), Trường Điện - Điện tử SEEE (EE2, EE-E8, ET1) và các trường/khoa khác (ME1, EM2, MI1, CH1).
- Giả định mô phỏng khoảng cách: Khoảng cách đi lại một chiều từ tâm đại diện của xã/phường w đến tọa độ văn phòng o được ước tính bằng khoảng cách đường chim bay Haversine (bán kính Trái Đất R = 6371,0 km) nhân hệ số quy đổi đường bộ 1,25. Ví dụ từ Phường Kim Liên (21.0048, 105.8285 — khu vực 319 Tây Sơn) đến FPT Tower Cầu Giấy (21.0282, 105.7885 — số 10 Phạm Văn Bạch) có khoảng cách tính sẵn là 6.1248 km (hiển thị: 6.12 km - Ước tính).


## CHƯƠNG 3. ĐIỀU KIỆN LỌC & MÔ HÌNH TOÁN HỌC (C1–C4, AHP 4×4, TOPSIS, SAW)


### 3.1. Hệ thống Điều kiện Lọc Đầu vào (Eligibility Filtering)

Một tin tuyển dụng chỉ được đưa vào bảng xếp hạng đa tiêu chí khi thỏa mãn đồng thời các điều kiện địa lý, mong muốn của sinh viên và yêu cầu tối thiểu của nhà tuyển dụng:

- Quy tắc bán kính nội đô & ngưỡng 50 km (tính trên số thực trước khi làm tròn, áp dụng xuyên ranh giới tỉnh): Với tin Onsite và Hybrid, văn phòng phải nằm trong bán kính người dùng chọn R_user (tối đa 50,0 km và bao gồm đúng mốc 50,0 km). Với văn phòng cách xa hơn 50,0 km, chỉ các tin có hình thức Remote mới được xét tuyển (trên giao diện vẫn hiển thị rõ số km ước tính tới văn phòng).
- Khớp mong muốn cá nhân: Hình thức làm việc trùng với lựa chọn (hoặc 'Any'), cấp độ vị trí nằm trong tập cấp độ mong muốn, và mức lương cao nhất của tin đạt mức kỳ vọng tối thiểu (salary_max >= min_expected_salary).
- Đạt yêu cầu tối thiểu của nhà tuyển dụng: Sinh viên đã tích chọn đủ 100% kỹ năng bắt buộc (is_mandatory = 1) của tin, đồng thời đạt gpa >= min_gpa, english_tier >= min_english_tier và internship_months >= min_exp_months.
- Xử lý lý do bị loại & tập rỗng: Mọi tin không đạt đều được ghi nhận lý do loại cụ thể. Khi tập kết quả đủ điều kiện rỗng (0 tin), hệ thống giữ nguyên các điều kiện đã đặt để phản ánh trung thực thực trạng hồ sơ (người dùng có thể mô phỏng tích thêm kỹ năng ở What-If hoặc bật công tắc mở rộng tùy chọn).


### 3.2. Công thức Toán học và Hệ số của 4 Tiêu chí Đánh giá (C1 – C4)


#### a) Tiêu chí C1 — Kỹ năng (Loại BENEFIT, miền giá trị [0, 100])

Mỗi kỹ năng của sinh viên chỉ có 2 trạng thái nhị phân: x_k = 1 (đã tích Có) hoặc x_k = 0 (chưa tích). Mỗi kỹ năng k yêu cầu trong tin tuyển dụng i mang trọng số w_ik lấy từ bảng job_skills (kỹ năng bắt buộc w_ik = 2,0; kỹ năng ưu tiên w_ik = 1,0). Tin tuyển dụng không yêu cầu kỹ năng cứng đầu vào nhận mặc định C1 = 100 điểm:


$$
C_{1,i} = \begin{cases} 100 & \text{nếu } S_i = \emptyset \\ 100 \times \dfrac{\sum_{k \in S_i} w_{ik} \cdot x_k}{\sum_{k \in S_i} w_{ik}} & \text{nếu } S_i \neq \emptyset \end{cases}
$$


#### b) Tiêu chí C2 — Lương (Loại BENEFIT, đơn vị: Triệu đồng/tháng)

Lấy trung bình cộng dải lương công bố của tin tuyển dụng (đảm bảo tính độc lập hoàn toàn với C1 và C4):


$$
C_{2,i} = \frac{\text{salary\_min}_i + \text{salary\_max}_i}{2}
$$


#### c) Tiêu chí C3 — Khoảng cách (Loại COST - Chi phí, đơn vị: km)

Dùng khoảng cách một chiều ước tính từ xã/phường của sinh viên tới văn phòng cho việc Onsite và Hybrid; việc Remote có chi phí đi lại bằng 0 km:


$$
C_{3,i} = \begin{cases} d_{w, o} = \text{Haversine}(\text{lat}_w, \text{lng}_w, \text{lat}_o, \text{lng}_o) \times 1.25 & \text{nếu work\_mode}_i \in \{\text{Onsite}, \text{Hybrid}\} \\ 0 & \text{nếu work\_mode}_i = \text{Remote} \end{cases}
$$


#### d) Tiêu chí C4 — Hồ sơ (Loại BENEFIT, thang điểm 10)

Điểm Hồ sơ được tổng hợp tuyến tính từ 4 thành phần quy đổi trên thang 10 theo đúng bộ hệ số trọng số:


$$
C_{4,i} = 0.20 \cdot S_{\text{NN}, i} + 0.25 \cdot S_{\text{KN}, i} + 0.15 \cdot S_{\text{GPA}, i} + 0.40 \cdot S_{\text{Ngành}, i}
$$

Quy tắc quy đổi từng thành phần trên thang 10 như sau:

- Thành phần Ngành (S_Ngành, hệ số 0,40): Với việc CNTT (job_field = 'IT'), nhóm ngành CNTT HUST nhận 10 điểm, nhóm Tự động hóa/ĐTVT nhận 8 điểm, trái ngành nhận 4 điểm. Với việc Tự động hóa (job_field = 'AUTOMATION'), nhóm Tự động hóa nhận 10 điểm, nhóm CNTT HUST nhận 8 điểm, nhóm khác nhận 4 điểm. Với các việc còn lại (job_field = 'OTHER'), đúng mã ngành mục tiêu nhận 10 điểm, khác ngành nhận 4 điểm.
- Thành phần Kinh nghiệm (S_KN, hệ số 0,25): Khi đạt mức yêu cầu (T_stu >= T_req), S_KN = min(10; 8,0 + 0,25 × (T_stu - T_req)); nếu thấp hơn (khi bật xem mở rộng), S_KN = max(2,0; 8,0 - 1,0 × (T_req - T_stu)).
- Thành phần Ngoại ngữ (S_NN, hệ số 0,20): Khi đạt bậc yêu cầu (E_stu >= E_req), S_NN = min(10; 8,0 + 1,0 × (E_stu - E_req)); nếu thấp hơn, S_NN = max(2,0; 8,0 - 2,5 × (E_req - E_stu)).
- Thành phần GPA (S_GPA, hệ số 0,15): Khi đạt chuẩn (G_stu >= G_req), S_GPA = min(10; 8,0 + 2,5 × (G_stu - G_req)); nếu thấp hơn, S_GPA = max(2,0; 8,0 - 6,0 × (G_req - G_stu)).


| Loại việc tuyển dụng | Nhóm ngành CNTT HUST (IT1, IT2, IT-E6/E7/E10/E15) | Nhóm Tự động hóa / ĐTVT (EE2, EE-E8, ET1) | Nhóm ngành khác (ME1, EM2, MI1, CH1) |
| --- | --- | --- | --- |
| Việc làm CNTT (IT) | 10,0 điểm | 8,0 điểm | 4,0 điểm |
| Việc làm Tự động hóa (AUTOMATION) | 8,0 điểm | 10,0 điểm | 4,0 điểm |
| Việc làm lĩnh vực khác (OTHER) | 4,0 điểm | 4,0 điểm | 10,0 điểm (nếu đúng mã ngành), 4,0 điểm (nếu khác) |


### 3.3. Xác định Trọng số bằng AHP 4×4 và Xếp hạng bằng TOPSIS / SAW

Ma trận so sánh cặp AHP có kích thước 4×4 theo thứ tự [C1: Kỹ năng, C2: Lương, C3: Khoảng cách, C4: Hồ sơ]. Trọng số mặc định là 40% / 30% / 20% / 10% (ứng với ma trận nhất quán a_jk = w_j / w_k có λ_max = 4,0000 và CR = 0%). Với n = 4, chỉ số ngẫu nhiên Saaty là RI_4 = 0,90; tỷ số nhất quán được kiểm tra theo điều kiện CR = CI / 0,90 < 0,10.


$$
r_{ij} = \frac{x_{ij}}{\sqrt{\sum_{k=1}^{m} x_{kj}^2}}, \quad v_{ij} = w_j \cdot r_{ij}, \quad D_i^+ = \sqrt{\sum_{j=1}^{4}(v_{ij} - v_j^+)^2}, \quad D_i^- = \sqrt{\sum_{j=1}^{4}(v_{ij} - v_j^-)^2}, \quad C_i^* = \frac{D_i^-}{D_i^+ + D_i^-}
$$

Trong đó A+ lấy giá trị lớn nhất trên các tiêu chí lợi ích (C1, C2, C4) và giá trị nhỏ nhất trên tiêu chí chi phí (C3 - Khoảng cách); ngược lại cho A-. Song song với TOPSIS, hệ thống tính điểm SAW chuẩn hóa Min-Max để đối chứng thứ hạng. Trường hợp chỉ có 1 phương án duy nhất đủ điều kiện (D+ = D- = 0), hệ thống gán C* = 1,0 và SAW = 1,0.


## CHƯƠNG 4. VÍ DỤ TÍNH TOÁN THỰC TẾ CÓ THỂ CHẠY LẠI & KẾT QUẢ NGHIỆM THU


### 4.1. Ví dụ Chạy Thực tế: Sinh viên tại 319 Tây Sơn, Phường Kim Liên (KV Ngã Tư Sở cũ)

Xét Hồ sơ mẫu #1 trong cơ sở dữ liệu: Nguyễn Minh Quân (CNTT KHMT - 319 Tây Sơn, P. Kim Liên) (MSSV: 20215001), ngành IT1 (Khoa học Máy tính (Computer Science)), GPA = 3.45/4.0, Ngoại ngữ bậc 5 (IELTS 7.0), kinh nghiệm 6 tháng, địa chỉ cư trú tại 'Số 319 Tây Sơn (khu vực Ngã Tư Sở cũ), Phường Kim Liên, Thành phố Hà Nội', bán kính tìm việc R = 25.0 km, lương tối thiểu kỳ vọng 12.0 triệu/tháng.

Minh họa chi tiết cách tính 4 tiêu chí đối với vị trí 'Junior Software Engineer (Python / Backend & AI)' (JOB-002) làm việc tại văn phòng 'FPT Tower Cầu Giấy — Số 10 Phạm Văn Bạch, Phường Cầu Giấy, Thành phố Hà Nội' (Hybrid):

- Khoảng cách một chiều ước tính: Từ Phường Kim Liên (21.0048, 105.8285) đến FPT Tower Cầu Giấy (21.0282, 105.7885): d = Haversine × 1,25 = 6.1248 km (hiển thị 6.12 km - Ước tính, thỏa mãn <= 25,0 km). Vì hình thức là Hybrid nên C3 = 6.12 km.
- Điểm Kỹ năng (C1): Sinh viên đã tích khớp 6/6 kỹ năng yêu cầu (tổng trọng số đạt 9.0/9.0) => C1 = 100.0 điểm.
- Điểm Lương trung bình (C2): Dải lương công bố [15.6; 26.1] triệu/tháng => C2 = (15.6 + 26.1) / 2 = 20.85 triệu/tháng.
- Điểm Hồ sơ (C4): 0.20×10.00 + 0.25×8.00 + 0.15×9.62 + 0.40×10.00 = 9.44 / 10 điểm (trong đó ngành IT1 ứng tuyển việc IT đạt tối đa 10,0 điểm).
- Kết quả xếp hạng trong tập 21 việc đủ điều kiện (với trọng số AHP mặc định 40% / 30% / 20% / 10%): D+ = 0.04754, D- = 0.07128, C* = 0.59992 (Hạng #12 TOPSIS, Hạng #2 SAW).


### 4.2. Bảng Top 10 Việc làm Xếp hạng Cao nhất của Hồ sơ #1 (Trích xuất trực tiếp từ Engine)


| Hạng | Mã tin | Vị trí, Văn phòng & Hình thức | C1 (+) | C2 (+) | C3 (-) / KC VP | C4 (+) | C* (TOPSIS) | Hạng SAW |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| #1 | JOB-015 | Fresher AI / Machine Learning Engineer (NLP & GenAI) (Trụ sở MoMo Phú Mỹ Hưng - Remote) | 88.89% | 20.65 tr | 0.0 km (VP: 1433.21 km) | 9.36 | 0.8683 | #5 (0.7389) |
| #2 | JOB-011 | Fresher AI / Machine Learning Engineer (NLP & GenAI) (VNG Hà Nội Peakview - Hybrid) | 88.89% | 21.1 tr | 1.84 km (VP: 1.84 km) | 9.36 | 0.8232 | #7 (0.7204) |
| #3 | JOB-005 | Fresher Software Engineer (Python / Backend & AI) (VNG Hà Nội Peakview - Remote) | 100.0% | 16.2 tr | 0.0 km (VP: 1.84 km) | 9.73 | 0.7921 | #1 (0.8365) |
| #4 | JOB-046 | Fresher Data Scientist / Data Engineer (Trụ sở MoMo Phú Mỹ Hưng - Remote) | 77.78% | 18.3 tr | 0.0 km (VP: 1433.21 km) | 9.39 | 0.7763 | #12 (0.5134) |
| #5 | JOB-007 | Fresher Software Engineer (Python / Backend & AI) (FPT F-Town Sài Gòn - Remote) | 100.0% | 15.3 tr | 0.0 km (VP: 1417.99 km) | 9.73 | 0.7726 | #3 (0.8177) |
| #6 | JOB-111 | Chuyên viên Mô hình hóa Định lượng & Phân tích Rủi ro (Quantitative Analyst) (Techcombank Lim Tower - Remote) | 75.0% | 18.65 tr | 0.0 km (VP: 1425.69 km) | 7.02 | 0.7651 | #19 (0.3971) |
| #7 | JOB-108 | Chuyên viên Mô hình hóa Định lượng & Phân tích Rủi ro (Quantitative Analyst) (Hội sở Techcombank Quang Trung - Hybrid) | 75.0% | 24.05 tr | 3.74 km (VP: 3.74 km) | 6.73 | 0.6956 | #15 (0.4434) |
| #8 | JOB-109 | Chuyên viên Mô hình hóa Định lượng & Phân tích Rủi ro (Quantitative Analyst) (MB Grand Tower - Onsite) | 75.0% | 18.75 tr | 3.28 km (VP: 3.28 km) | 7.02 | 0.6688 | #20 (0.3495) |
| #9 | JOB-039 | Fresher Data Scientist / Data Engineer (Hội sở Techcombank Quang Trung - Hybrid) | 77.78% | 18.45 tr | 3.74 km (VP: 3.74 km) | 9.39 | 0.6562 | #14 (0.4599) |
| #10 | JOB-107 | Chuyên viên Mô hình hóa Định lượng & Phân tích Rủi ro (Quantitative Analyst) (Hội sở Techcombank Quang Trung - Hybrid) | 75.0% | 18.25 tr | 3.74 km (VP: 3.74 km) | 7.02 | 0.6416 | #21 (0.3322) |


### 4.3. Thống kê Lý do Loại Tin và Đối chiếu Các Kịch bản Địa lý / What-If


| Mã điều kiện | Mô tả lý do không đưa vào bảng xếp hạng (Hồ sơ #1) | Số tin vi phạm |
| --- | --- | --- |
| over_50km_not_remote | Văn phòng cách > 50 km nhưng không phải việc Remote | 8 |
| exceeds_user_radius | Vượt quá bán kính di chuyển đã chọn (<= 50 km) | 4 |
| work_mode_mismatch | Không khớp hình thức làm việc mong muốn | 0 |
| level_mismatch | Không khớp cấp độ vị trí tuyển dụng | 0 |
| below_min_salary | Mức lương tối đa thấp hơn kỳ vọng của sinh viên | 15 |
| missing_mandatory_skills | Chưa tích đủ 100% kỹ năng bắt buộc của tin | 80 |
| below_min_gpa | GPA của sinh viên thấp hơn mức tối thiểu yêu cầu | 0 |
| below_min_english | Trình độ Ngoại ngữ thấp hơn bậc tối thiểu yêu cầu | 0 |
| below_min_experience | Số tháng Kinh nghiệm thấp hơn mức tối thiểu yêu cầu | 8 |

Tổng hợp kiểm chứng trên các kịch bản địa lý và mô phỏng độ nhạy What-If:

- Kịch bản Nội đô TP. Hồ Chí Minh (Hồ sơ mẫu #8 — Phường Diên Hồng, TP.HCM): Có 9 việc làm đủ điều kiện (gồm các văn phòng tại Khu CNC Tăng Nhơn Phú, Tân Thuận, Bến Thành, Sài Gòn, Tân Bình trong bán kính 25 km và các việc Remote).
- Kịch bản Xa hơn 50 km (Hồ sơ mẫu #9 — Phường Hải Châu, TP. Đà Nẵng, cách >700 km tới cả Hà Nội và TP.HCM): Có 9 việc làm đủ điều kiện và 100% đều thuộc hình thức Remote (chi phí đi lại C3 = 0 km, vẫn hiển thị đầy đủ khoảng cách ước tính tới văn phòng).
- Kịch bản Kiểm thử Biên 49,9 / 50,0 / 50,1 km (tới FPT Tower Cầu Giấy với bán kính chọn 50,0 km): Tại Xã Lương Tài (49,90 km) và Phường Phố Hiến (đúng 50,00 km), các tin Onsite/Hybrid tại FPT Tower được chấp nhận; tại Phường Vĩnh Yên (50,10 km), các tin Onsite/Hybrid tại FPT Tower bị loại chính xác với lý do 'over_50km_not_remote'.
- Kịch bản Mô phỏng What-If (Hồ sơ #1 tích bổ sung Java, Spring Boot và OOP): Số lượng việc đủ điều kiện tăng từ 21 lên 28 tin (mở khóa +7 việc làm gắn nhãn 'Mới đủ điều kiện').


## CHƯƠNG 5. HƯỚNG DẪN CHẠY LẠI DỰ ÁN & SỬ DỤNG PHẦN MỀM

Dự án hỗ trợ chạy ở cả 2 chế độ (Máy chủ Python + SQLite hoặc Mở trực tiếp tệp HTML trên trình duyệt) và có bộ kiểm thử tự động:


```powershell
# 1. Nâng cấp / khởi tạo CSDL SQLite v2.0 và xuất dữ liệu chạy trực tiếp
python backend/database/seed_data.py
python backend/database/export_frontend_snapshot.py

# 2. Chạy bộ kiểm thử tự động (kiểm tra khóa ngoại, biên 49.9/50/50.1km & đối khớp Python == JS)
python backend/tests/test_dss_engine.py

# 3. Sinh đồng bộ Báo cáo Markdown (.md) và Microsoft Word (.docx)
python docs/generate_docx_report.py

# 4. Khởi chạy Máy chủ Web & REST API tại http://127.0.0.1:8000
python backend/main.py
```

