# HUST CareerDSS v2.0 — Hệ Trợ Giúp Quyết Định Tìm Việc Làm Cho Sinh Viên Tốt Nghiệp

Đồ án môn học **Hệ trợ giúp quyết định (Decision Support Systems - DSS)** tại Đại học Bách Khoa Hà Nội (HUST).

---

## 1. Điểm Mới Nổi Bật (Phiên bản v2.0)

- **Lược đồ CSDL 14 bảng chuẩn 3NF (`backend/database/schema.sql`)**:
  - Chuẩn hóa địa giới hành chính 2 cấp năm 2025 (**34 Tỉnh/TP** → **Xã/Phường/Đặc khu**, trọn bộ **126 Xã/Phường mới của Hà Nội**, các phường trọng điểm TP.HCM & các tỉnh) kèm tra cứu địa chỉ cũ 1–nhiều (`legacy_address_aliases`, ví dụ *Ngã Tư Sở* → *Phường Kim Liên / Phường Đống Đa / Phường Khương Đình*).
  - Tách thực thể **Văn phòng (`offices`)** khỏi **Doanh nghiệp (`companies`)** và lưu sẵn khoảng cách một chiều `Haversine × 1,25` theo khóa ghép `(ward_code, office_code)`.
  - Bảo toàn lịch sử tư vấn (`dss_sessions`) qua nhãn `model_version` (`v1_6criteria` và `v2_4criteria`).
- **Tạo mới & Lưu Hồ sơ Sinh viên ở cả 2 chế độ**:
  - Biểu mẫu **➕ Tạo hồ sơ** mặc định `Thành phố Hà Nội`, lưu qua REST API `/api/students` (trong cùng giao dịch SQLite) hoặc `localStorage` khi mở trực tiếp `frontend/index.html`.
- **Kỹ năng tích chọn Có / Không & Mô hình 4 Tiêu chí Độc lập**:
  - **C1 — Kỹ năng (+)**: `100 × Σ(w_k · x_k) / Σ(w_k)` (trạng thái nhị phân `x_k ∈ {0, 1}`, tin không yêu cầu kỹ năng nhận `100`).
  - **C2 — Lương (+)**: `(salary_min + salary_max) / 2` (triệu đồng/tháng).
  - **C3 — Khoảng cách (-)**: Khoảng cách một chiều ước tính cho `Onsite`/`Hybrid` (trong bán kính chọn tối đa `50 km`); bằng `0 km` cho `Remote` (với văn phòng `> 50 km`, chỉ xét việc `Remote` và vẫn hiển thị số km ước tính).
  - **C4 — Hồ sơ (+)**: `0,20×Ngoại ngữ + 0,25×Kinh nghiệm + 0,15×GPA + 0,40×Ngành` (điểm Ngành: việc CNTT nhận `CNTT HUST = 10, Tự động hóa = 8, Trái ngành = 4`; việc Tự động hóa nhận `Tự động hóa = 10, CNTT HUST = 8, Khác = 4`).
- **AHP 4×4 (`RI = 0,90`, mặc định `40% / 30% / 20% / 10%`) + TOPSIS / SAW + What-If**:
  - Đồng bộ 100% kết quả giữa Python và JavaScript, gắn nhãn **"🆕 Mới đủ điều kiện"** trong mô phỏng What-If.

---

## 2. Cấu trúc Dự án

```text
Hệ trợ giúp quyết định/
├── backend/
│   ├── database/
│   │   ├── schema.sql                     # Lược đồ CSDL 14 bảng chuẩn 3NF
│   │   ├── vn_admin_2025.py               # Danh mục 34 Tỉnh/TP, 126 Xã/Phường Hà Nội & ánh xạ địa chỉ cũ
│   │   ├── seed_data.py                   # Script nâng cấp & nạp dữ liệu mẫu (giữ lịch sử dss_sessions)
│   │   ├── dss_job_matching.db            # Tệp CSDL SQLite cục bộ
│   │   └── export_frontend_snapshot.py    # Xuất Snapshot đồng bộ sang JSON & JS
│   ├── services/
│   │   └── dss_engine.py                  # Engine lọc điều kiện, chấm điểm C1..C4, AHP 4x4, TOPSIS, SAW, What-If
│   ├── tests/
│   │   └── test_dss_engine.py             # Kiểm thử biên 49.9/50/50.1km & đối khớp Python == Node.js JS
│   └── main.py                            # Máy chủ REST API (/api/students, /api/dss/...) & giao diện Web
├── frontend/
│   ├── index.html                         # Giao diện Web chạy qua Server hoặc mở trực tiếp
│   └── src/
│       ├── app.js                         # Điều khiển UI, Tạo/Lưu hồ sơ, Tra cứu địa chỉ cũ, Radar 4 trục
│       ├── dss_client_engine.js           # Engine JavaScript đồng bộ tuyệt đối với Python
│       ├── styles.css                     # Stylesheet giao diện
│       └── data/db_snapshot.js            # Dữ liệu phát hành tĩnh (hồ sơ mẫu + khoảng cách tính sẵn)
├── docs/
│   ├── Bao_Cao_Giua_Ky_DSS.md             # Báo cáo chi tiết v2.0 (Markdown + ERD + Từ điển dữ liệu 14 bảng)
│   ├── Bao_Cao_Giua_Ky_DSS.docx           # Báo cáo chi tiết v2.0 (Microsoft Word đồng bộ)
│   ├── generate_docx_report.py            # Trình sinh đồng thời cả .md và .docx từ kết quả chạy thực tế
│   └── Cam_Nang_Git_Toan_Tap.md           # Tài liệu hướng dẫn Git & quản lý dự án
└── run_dss_app.bat                        # Chạy nhanh Server & mở trình duyệt tại cổng 8000
```

---

## 3. Hướng dẫn Chạy & Kiểm thử

```powershell
# 1. Nâng cấp CSDL SQLite & xuất Snapshot
python backend/database/seed_data.py
python backend/database/export_frontend_snapshot.py

# 2. Chạy bộ kiểm thử nghiệm thu toàn diện (Python + Node.js)
python backend/tests/test_dss_engine.py

# 3. Sinh lại Báo cáo Markdown & Word đồng bộ
python docs/generate_docx_report.py

# 4. Khởi chạy ứng dụng tại http://127.0.0.1:8000 (hoặc nháy đúp run_dss_app.bat / mở frontend/index.html)
python backend/main.py
```
