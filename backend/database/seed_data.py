# -*- coding: utf-8 -*-
"""
Script nâng cấp & khởi tạo Cơ sở dữ liệu (SQLite v2.0) cho đề tài:
HỆ TRỢ GIÚP QUYẾT ĐỊNH: TRỢ GIÚP SINH VIÊN TỐT NGHIỆP TÌM VIỆC LÀM (HUST CareerDSS v2.0)

Đặc điểm:
- Chuẩn hóa 3NF gồm 14 bảng: provinces, wards, legacy_address_aliases, majors, skills,
  companies, offices, ward_office_distances, jobs, job_skills, student_profiles,
  student_skills, criteria, dss_sessions.
- Bảo toàn lịch sử tư vấn (dss_sessions) từ bản cũ (gắn model_version = 'v1_6criteria')
  và các hồ sơ người dùng tự tạo (is_sample = 0) khi nâng cấp trên bản sao cục bộ.
- Tính sẵn khoảng cách một chiều Haversine * 1.25 (không làm tròn sớm) cho mọi cặp (ward_code, office_code).
"""

from __future__ import annotations

import json
import os
import random
import sqlite3
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.database.vn_admin_2025 import (
    ALL_WARDS_2025,
    FPT_TOWER_LAT,
    FPT_TOWER_LNG,
    LEGACY_ADDRESS_ALIASES,
    PROVINCES_2025,
    haversine_road_km,
)

SCHEMA_PATH = BASE_DIR / "schema.sql"
DB_PATH = BASE_DIR / "dss_job_matching.db"
SEED_EXPORT_JSON = BASE_DIR / "seed_preview.json"

# 1. Danh mục Chương trình Đào tạo Chính thức tại ĐHBK Hà Nội (HUST)
MAJORS: List[Tuple[str, str, str, str, str]] = [
    # Nhóm CNTT HUST (domain_group = 'IT_HUST')
    ("IT1", "Khoa học Máy tính (Computer Science)", "Trường CNTT & Truyền thông (SoICT)", "IT_HUST", "Chương trình mũi nhọn về AI, Khoa học dữ liệu, Thuật toán và Hệ thống thông minh."),
    ("IT2", "Kỹ thuật Máy tính (Computer Engineering)", "Trường CNTT & Truyền thông (SoICT)", "IT_HUST", "Chương trình chuyên sâu Kỹ thuật phần mềm, Mạng, Cloud, Hệ thống nhúng & An toàn thông tin."),
    ("IT-E10", "Khoa học Dữ liệu và Trí tuệ Nhân tạo (Data Science & AI)", "Trường CNTT & Truyền thông (SoICT)", "IT_HUST", "Chương trình tiên tiến giảng dạy bằng tiếng Anh về Machine Learning, Deep Learning, LLM & Big Data."),
    ("IT-E6", "Công nghệ Thông tin Việt - Nhật (HEDSPI)", "Trường CNTT & Truyền thông (SoICT)", "IT_HUST", "Chương trình đào tạo Kỹ sư CNTT chất lượng cao định hướng thị trường Nhật Bản & Toàn cầu."),
    ("IT-E7", "Công nghệ Thông tin Toàn cầu (Global ICT)", "Trường CNTT & Truyền thông (SoICT)", "IT_HUST", "Chương trình tiên tiến đào tạo Kỹ sư phần mềm & hệ thống quốc tế bằng tiếng Anh."),
    ("IT-E15", "An toàn Không gian số (Cyber Security)", "Trường CNTT & Truyền thông (SoICT)", "IT_HUST", "Chương trình tiên tiến chuyên sâu về An ninh mạng, Bảo mật ứng dụng và Điều tra số."),

    # Nhóm Tự động hóa & Điện tử - Viễn thông (domain_group = 'AUTOMATION')
    ("EE2", "Kỹ thuật Điều khiển và Tự động hóa", "Trường Điện - Điện tử (SEEE)", "AUTOMATION", "Điều khiển tự động, PLC/SCADA, Robot công nghiệp, Hệ thống điều khiển nhúng & Nhà máy thông minh."),
    ("EE-E8", "Điều khiển và Tự động hóa (Chương trình tiên tiến)", "Trường Điện - Điện tử (SEEE)", "AUTOMATION", "Chương trình tiên tiến về Robotics, Tự động hóa quá trình và IoT công nghiệp."),
    ("ET1", "Kỹ thuật Điện tử - Viễn thông", "Trường Điện - Điện tử (SEEE)", "AUTOMATION", "Thiết kế vi mạch VLSI/FPGA, Phần cứng nhúng, IoT và Mạng viễn thông thế hệ mới."),

    # Nhóm Ngành khác / Trái ngành khi ứng tuyển CNTT (domain_group = 'OTHER')
    ("ME1", "Kỹ thuật Cơ điện tử (Mechatronics)", "Trường Cơ khí (SME)", "OTHER", "Thiết kế cơ khí CAD/CAM/CAE, hệ thống cơ điện tử và dây chuyền sản xuất tự động."),
    ("EM2", "Quản trị Kinh doanh & Phân tích Kinh doanh (Business Analytics)", "Trường Kinh tế (SEM)", "OTHER", "Phân tích nghiệp vụ, quản trị sản phẩm, chuỗi cung ứng số và vận hành doanh nghiệp."),
    ("MI1", "Toán - Tin (Mathematics and Informatics)", "Khoa Toán - Tin (FAMI)", "OTHER", "Mô hình hóa toán học, tối ưu hóa, thống kê ứng dụng và tính toán khoa học."),
    ("CH1", "Kỹ thuật Hóa học / Vật liệu (Trái ngành kỹ thuật)", "Trường Hóa & Khoa học Sự sống / Vật liệu", "OTHER", "Đại diện sinh viên khối kỹ thuật khác chuyển hướng sang công nghệ / dữ liệu."),
]

# 2. Danh mục 65 Kỹ năng (Ở phía sinh viên dùng trạng thái tích chọn Có/Không)
SKILLS: List[Tuple[str, str, str]] = [
    # Programming (1..12)
    ("Python", "Programming", "Ngôn ngữ lập trình đa dụng cho AI, Data, Backend"),
    ("Java", "Programming", "Ngôn ngữ lập trình hướng đối tượng cho hệ thống Enterprise/Ngân hàng"),
    ("JavaScript / TypeScript", "Programming", "Ngôn ngữ phát triển Web Frontend & Fullstack"),
    ("C / C++", "Programming", "Ngôn ngữ hiệu năng cao cho Nhúng, Vi mạch, Thuật toán"),
    ("C# / .NET", "Programming", "Nền tảng phát triển phần mềm doanh nghiệp của Microsoft"),
    ("Golang", "Programming", "Ngôn ngữ lập trình hệ thống phân tán, Microservices hiệu năng cao"),
    ("SQL & Cơ sở dữ liệu", "Programming", "Truy vấn và thiết kế CSDL quan hệ PostgreSQL/MySQL/Oracle"),
    ("Cấu trúc dữ liệu & Giải thuật", "Programming", "Nền tảng tư duy thuật toán và tối ưu hóa"),
    ("Lập trình Hướng đối tượng (OOP)", "Programming", "Nguyên lý thiết kế phần mềm SOLID, Design Patterns"),
    ("Rust", "Programming", "Ngôn ngữ hệ thống an toàn bộ nhớ"),
    ("MATLAB / Simulink", "Programming", "Mô phỏng tính toán kỹ thuật, điều khiển, xử lý tín hiệu"),
    ("R / Thống kê ứng dụng", "Programming", "Phân tích thống kê và mô hình hóa dữ liệu"),

    # Web_Mobile (13..22)
    ("React.js / Next.js", "Web_Mobile", "Thư viện và framework phát triển giao diện Web hiện đại"),
    ("Node.js / Express / NestJS", "Web_Mobile", "Xây dựng RESTful API & Realtime Backend"),
    ("Spring Boot", "Web_Mobile", "Framework Java phổ biến nhất cho Microservices & Banking"),
    ("FastAPI / Django", "Web_Mobile", "Framework phát triển Web API bằng Python"),
    ("Flutter / React Native", "Web_Mobile", "Phát triển ứng dụng di động đa nền tảng"),
    ("HTML5 / CSS3 / Tailwind", "Web_Mobile", "Thiết kế giao diện Web đáp ứng (Responsive UI)"),
    ("RESTful API / GraphQL", "Web_Mobile", "Thiết kế và tích hợp dịch vụ Web"),
    ("Android (Kotlin) / iOS (Swift)", "Web_Mobile", "Phát triển ứng dụng di động Native"),
    ("Microservices Architecture", "Web_Mobile", "Kiến trúc dịch vụ phân tán quy mô lớn"),
    ("Automated Testing / Selenium", "Web_Mobile", "Kiểm thử tự động phần mềm QA/Automation QC"),

    # Data_AI (23..32)
    ("Machine Learning (Scikit-learn/XGBoost)", "Data_AI", "Huấn luyện mô hình học máy có giám sát và không giám sát"),
    ("Deep Learning (PyTorch / TensorFlow)", "Data_AI", "Mạng nơ-ron sâu cho thị giác máy tính và xử lý ngôn ngữ"),
    ("Xử lý Ngôn ngữ Tự nhiên (NLP / LLM / RAG)", "Data_AI", "Ứng dụng mô hình ngôn ngữ lớn, Chatbot, trích xuất thông tin"),
    ("Thị giác Máy tính (Computer Vision / OpenCV)", "Data_AI", "Nhận diện ảnh, video, OCR, kiểm tra lỗi sản phẩm công nghiệp"),
    ("Phân tích Dữ liệu (Pandas / NumPy)", "Data_AI", "Làm sạch, biến đổi và khai phá dữ liệu (EDA)"),
    ("Power BI / Tableau", "Data_AI", "Trực quan hóa dữ liệu và xây dựng Dashboard báo cáo"),
    ("Apache Spark / Kafka / Airflow", "Data_AI", "Xây dựng đường ống dữ liệu lớn (Big Data Pipeline / ETL)"),
    ("Data Warehouse (Snowflake / BigQuery)", "Data_AI", "Kho dữ liệu đám mây và mô hình hóa chiều (Star Schema)"),
    ("MLOps (MLflow / Docker for AI)", "Data_AI", "Triển khai và giám sát mô hình AI trên môi trường thực tế"),
    ("Xác suất Thống kê & Tối ưu hóa", "Data_AI", "Toán ứng dụng cho Khoa học dữ liệu và Hệ trợ giúp quyết định"),

    # System_DevOps (33..40)
    ("Git / GitHub / GitLab CI", "System_DevOps", "Quản lý phiên bản mã nguồn và cộng tác nhóm"),
    ("Docker & Containerization", "System_DevOps", "Đóng gói và triển khai ứng dụng bằng Container"),
    ("Kubernetes (K8s)", "System_DevOps", "Điều phối container tự động trên Cloud"),
    ("AWS / Google Cloud / Azure", "System_DevOps", "Dịch vụ điện toán đám mây công cộng"),
    ("Linux / Shell Scripting", "System_DevOps", "Quản trị hệ điều hành máy chủ Linux và tự động hóa Bash"),
    ("CI/CD Pipelines (Jenkins / GitHub Actions)", "System_DevOps", "Tự động hóa tích hợp và triển khai liên tục"),
    ("An toàn thông tin (Cybersecurity / Pentest)", "System_DevOps", "Bảo mật ứng dụng Web, mạng và kiểm thử xâm nhập"),
    ("Redis / Elasticsearch / Message Queue", "System_DevOps", "Tối ưu bộ nhớ đệm và tìm kiếm toàn văn"),

    # Embedded_Hardware (41..48)
    ("Vi điều khiển (STM32 / ARM / ESP32)", "Embedded_Hardware", "Lập trình Firmware cho thiết bị nhúng và IoT"),
    ("RTOS / Embedded Linux", "Embedded_Hardware", "Hệ điều hành thời gian thực cho hệ thống nhúng"),
    ("Thiết kế Vi mạch (Verilog / VHDL / FPGA)", "Embedded_Hardware", "Thiết kế IC số, ASIC, FPGA Verification"),
    ("Thiết kế Mạch PCB (Altium / OrCAD)", "Embedded_Hardware", "Thiết kế sơ đồ nguyên lý và mạch in phần cứng"),
    ("PLC / SCADA / HMI (Siemens / Mitsubishi)", "Embedded_Hardware", "Lập trình điều khiển tự động hóa dây chuyền công nghiệp"),
    ("CAD / CAM / SolidWorks / AutoCAD", "Embedded_Hardware", "Thiết kế cơ khí 3D và mô phỏng kết cấu"),
    ("ROS / Robot Điều khiển Chuyển động", "Embedded_Hardware", "Hệ điều hành Robot và điều khiển động cơ Servo/Step"),
    ("Giao thức Công nghiệp (CAN / Modbus / MQTT)", "Embedded_Hardware", "Truyền thông thiết bị IoT, ô tô và nhà máy"),

    # Business_Domain (49..56)
    ("Phân tích Nghiệp vụ (Business Analysis / UML / BPMN)", "Business_Domain", "Thu thập yêu cầu, viết tài liệu SRS/BRD, vẽ quy trình"),
    ("Quản lý Sản phẩm (Product Management / Agile Scrum)", "Business_Domain", "Xây dựng Product Backlog, User Story, Roadmap"),
    ("Hệ thống ERP (SAP / Odoo)", "Business_Domain", "Tư vấn và triển khai phần mềm hoạch định nguồn lực doanh nghiệp"),
    ("Phân tích Tài chính & Rủi ro (FinTech / Credit Scoring)", "Business_Domain", "Đánh giá rủi ro tín dụng, ngân hàng số, thanh toán"),
    ("Quản trị Chuỗi cung ứng & Logistics (Supply Chain)", "Business_Domain", "Tối ưu tồn kho, vận tải, dự báo nhu cầu"),
    ("Digital Marketing & Growth Analytics", "Business_Domain", "Phân tích hành vi người dùng, phễu chuyển đổi, A/B Testing"),
    ("UI/UX Design & Figma Prototyping", "Business_Domain", "Thiết kế trải nghiệm người dùng và nguyên mẫu giao diện"),
    ("Excel Nâng cao & VBA", "Business_Domain", "Mô hình hóa bảng tính và tự động hóa báo cáo văn phòng"),

    # SoftSkill (57..61)
    ("Giải quyết vấn đề & Tư duy phản biện", "SoftSkill", "Phân tích nguyên nhân gốc rễ và ra quyết định logic"),
    ("Làm việc nhóm & Giao tiếp Kỹ thuật", "SoftSkill", "Phối hợp đa phòng ban và trình bày giải pháp rõ ràng"),
    ("Thuyết trình & Viết báo cáo chuyên nghiệp", "SoftSkill", "Trình bày ý tưởng trước khách hàng và ban lãnh đạo"),
    ("Quản lý thời gian & Chịu áp lực công việc", "SoftSkill", "Hoàn thành deadline trong môi trường tốc độ cao"),
    ("Khả năng tự học công nghệ mới", "SoftSkill", "Chủ động nghiên cứu tài liệu tiếng Anh và thích nghi nhanh"),

    # Language (62..65)
    ("Tiếng Anh Giao tiếp & Đọc hiểu Tài liệu", "Language", "Tương đương TOEIC 600+ / IELTS 5.5+"),
    ("Tiếng Anh Thương mại & Thuyết trình (IELTS 6.5+)", "Language", "Làm việc trực tiếp với khách hàng Âu - Mỹ - Sing"),
    ("Tiếng Nhật (JLPT N3 / N2)", "Language", "Làm việc với doanh nghiệp Nhật Bản / BrSE"),
    ("Tiếng Hàn / Tiếng Trung Giao tiếp", "Language", "Làm việc tại các tập đoàn FDI Hàn Quốc / Đài Loan / Trung Quốc"),
]

# 3. Danh mục 25 Doanh nghiệp Tuyển dụng
COMPANIES: List[Tuple[str, str, str, str, float, str, str]] = [
    ("Tập đoàn Công nghiệp - Viễn thông Quân đội (Viettel)", "Viettel", "Telecom, AI, CyberSecurity & Aerospace", "Enterprise", 4.5, "https://viettel.com.vn", "Tập đoàn công nghệ - viễn thông hàng đầu Việt Nam."),
    ("FPT Software", "FPT Software", "Global IT Services & Digital Transformation", "Enterprise", 4.2, "https://fptsoftware.com", "Công ty phần mềm lớn nhất Việt Nam với hệ thống văn phòng tại Cầu Giấy, Hòa Lạc và TP.HCM."),
    ("VNG Corporation", "VNG", "Internet, Cloud, Gaming, Zalo & AI", "Large", 4.4, "https://vng.com.vn", "Kỳ lân công nghệ Việt Nam với trụ sở tại Hà Nội và VNG Campus tại TP.HCM."),
    ("Shopee / Sea Group Vietnam", "Shopee VN", "E-Commerce & FinTech", "MNC", 4.3, "https://careers.shopee.vn", "Tập đoàn thương mại điện tử hàng đầu Đông Nam Á."),
    ("VinBigdata / Vingroup Tech", "VinBigdata", "Generative AI, Smart City & Automotive AI", "Large", 4.2, "https://vinbigdata.com", "Nghiên cứu và phát triển các giải pháp AI, LLM tiếng Việt."),
    ("Samsung R&D Institute Vietnam (SRV)", "Samsung R&D", "Mobile R&D, Embedded, AI & Network", "MNC", 4.4, "https://samsung.com/vn", "Trung tâm R&D lớn nhất Đông Nam Á của Samsung tại Tây Hồ Tây, Hà Nội."),
    ("Bosch Global Software Technologies Vietnam", "Bosch VN", "Automotive Embedded, IoT & Enterprise IT", "MNC", 4.5, "https://bosch.com.vn", "Tập đoàn công nghệ Đức với trung tâm phần mềm tại Hà Nội và TP.HCM."),
    ("LG Electronics Development Vietnam (LGDV)", "LG R&D", "Automotive Infotainment, WebOS & Embedded", "MNC", 4.3, "https://lg.com/vn", "Trung tâm R&D phần mềm ô tô và thiết bị thông minh của LG."),
    ("Ngân hàng TMCP Kỹ thương Việt Nam (Techcombank)", "Techcombank", "Digital Banking, Data Analytics & Cloud", "Enterprise", 4.4, "https://techcombank.com", "Ngân hàng đi đầu về chuyển đổi số, dữ liệu lớn và AI tài chính."),
    ("Công ty Cổ phần MISA", "MISA", "SaaS, ERP, FinTech & AI Accounting", "Large", 4.1, "https://misa.vn", "Doanh nghiệp phần mềm sản phẩm SaaS/ERP hàng đầu Việt Nam."),
    ("CMC Global / CMC Technology", "CMC", "Cloud, Software Outsourcing & Security", "Large", 4.0, "https://cmcglobal.com.vn", "Tập đoàn công nghệ lớn với Creative Space tại Hà Nội và TP.HCM."),
    ("NashTech Vietnam", "NashTech", "Software Engineering, Data & Cloud", "MNC", 4.3, "https://nashtechglobal.com", "Công ty công nghệ thuộc tập đoàn Harvey Nash (Anh Quốc)."),
    ("Sun* Inc. (Sun Asterisk Vietnam)", "Sun*", "Digital Creative Studio & Japan IT", "Large", 4.2, "https://sun-asterisk.vn", "Studio phát triển sản phẩm số, mạnh về đào tạo kỹ sư Việt - Nhật."),
    ("One Mount Group", "One Mount", "Tech Ecosystem & FinTech", "Large", 4.3, "https://onemount.com", "Hệ sinh thái công nghệ lớn tại Times City, gần ĐHBK Hà Nội."),
    ("Ngân hàng TMCP Quân Đội (MB Bank Digital)", "MB Bank", "Banking IT, Super App & Core Banking", "Enterprise", 4.2, "https://mbbank.com.vn", "Khối Ngân hàng số MB với quy mô giao dịch hàng đầu Việt Nam."),
    ("FPT Smart Cloud (FPT.AI)", "FPT Smart Cloud", "Cloud Computing, Conversational AI & GPU Cloud", "Large", 4.3, "https://fptsmartcloud.com", "Đơn vị mũi nhọn về AI và Cloud của Tập đoàn FPT."),
    ("Dolphin Technology Vietnam Center", "Dolphin Tech", "Semiconductor, IC Design & Layout", "MNC", 4.3, "https://dolphin-vc.com", "Trung tâm thiết kế vi mạch bán dẫn Hoa Kỳ tại Hà Nội."),
    ("FPT Semiconductor", "FPT Semi", "VLSI, FPGA, Physical Design & Verification", "Large", 4.2, "https://fpt.com", "Thiết kế và phát triển chip bán dẫn thương hiệu Việt."),
    ("ABB Automation & Robotics Vietnam", "ABB Vietnam", "Industrial Automation, Robotics & Smart Grid", "MNC", 4.5, "https://global.abb", "Tập đoàn Thụy Điển - Thụy Sĩ dẫn đầu về tự động hóa và robot."),
    ("Siemens Vietnam", "Siemens", "Factory Automation & Digital Industries", "MNC", 4.6, "https://siemens.com.vn", "Tập đoàn công nghệ công nghiệp Đức tại Hà Nội và TP.HCM."),
    ("Canon Vietnam", "Canon VN", "Mechatronics, Manufacturing Engineering & QA", "MNC", 4.0, "https://canon.com.vn", "Doanh nghiệp chế tạo lớn tại KCN Bắc Thăng Long."),
    ("Viettel High Tech (VHT)", "Viettel High Tech", "5G Hardware, Aerospace & Embedded AI", "Enterprise", 4.5, "https://viettelhightech.vn", "Tổng công ty Công nghệ cao Viettel."),
    ("MoMo (M_Service)", "MoMo", "Super App, FinTech & AI Recommender", "Large", 4.3, "https://momo.vn", "Siêu ứng dụng tài chính tại TP.HCM và Hà Nội."),
    ("Base.vn", "Base.vn", "B2B SaaS Platform & Product Management", "SME", 4.2, "https://base.vn", "Nền tảng quản trị doanh nghiệp SaaS phổ biến tại Việt Nam."),
    ("KPMG Digital & Tech Consulting Vietnam", "KPMG Vietnam", "ERP Consulting, Data Analytics & BA", "MNC", 4.3, "https://kpmg.com/vn", "Khối tư vấn công nghệ và chuyển đổi số thuộc Big4."),
]

# 4. Danh mục 34 Văn phòng Cụ thể tại Hà Nội & TP. Hồ Chí Minh
OFFICES: List[Tuple[str, str, str, str, str, float, float]] = [
    # Hà Nội
    ("OFF_FPT_CG", "FPT Software", "HN_CAU_GIAY", "FPT Tower Cầu Giấy", "Số 10 Phạm Văn Bạch", FPT_TOWER_LAT, FPT_TOWER_LNG),
    ("OFF_FPT_HL", "FPT Software", "HN_HOA_LAC", "FPT F-Ville Hòa Lạc", "Km29 Đại lộ Thăng Long, Khu CNC Hòa Lạc", 21.0028, 105.5268),
    ("OFF_FPTSMART_CG", "FPT Smart Cloud", "HN_CAU_GIAY", "FPT Smart Cloud Tower", "Số 10 Phạm Văn Bạch", 21.0282, 105.7885),
    ("OFF_FPTSEMI_CG", "FPT Semi", "HN_CAU_GIAY", "FPT Semiconductor Lab", "Số 10 Phạm Văn Bạch", 21.0282, 105.7885),
    ("OFF_VIETTEL_CG", "Viettel", "HN_CAU_GIAY", "Trụ sở Tập đoàn Viettel", "Lô D26 Khu ĐTM Cầu Giấy, đường Tôn Thất Thuyết", 21.0258, 105.7852),
    ("OFF_VHT_CG", "Viettel High Tech", "HN_CAU_GIAY", "Tòa nhà Viettel High Tech", "Số 380 Lạc Long Quân / Khu CNC Cầu Giấy", 21.0265, 105.7860),
    ("OFF_VHT_HL", "Viettel High Tech", "HN_HOA_LAC", "Trung tâm R&D Viettel Hòa Lạc", "Khu Công nghệ cao Hòa Lạc", 21.0045, 105.5315),
    ("OFF_VNG_HN", "VNG", "HN_DONG_DA", "VNG Hà Nội Peakview", "Tòa nhà Peakview Tower, số 36 Hoàng Cầu", 21.0168, 105.8225),
    ("OFF_SHOPEE_HN", "Shopee VN", "HN_NGOC_HA", "Shopee Capital Place", "Số 29 Liễu Giai", 21.0318, 105.8135),
    ("OFF_VINBIGDATA_HN", "VinBigdata", "HN_PHUC_LOI", "Văn phòng VinBigdata Symphony", "Tòa nhà Symphony, đường Chu Huy Mân, Vinhomes Riverside", 21.0435, 105.9215),
    ("OFF_SAMSUNG_HN", "Samsung R&D", "HN_XUAN_DINH", "Trung tâm R&D Samsung (SRV)", "Số 1 Phạm Văn Đồng / Khu ĐTM Tây Hồ Tây", 21.0615, 105.7928),
    ("OFF_BOSCH_HN", "Bosch VN", "HN_TU_LIEM", "Bosch Hà Nội Handico", "Tòa nhà Handico, đường Phạm Hùng", 21.0162, 105.7818),
    ("OFF_LG_HN", "LG R&D", "HN_TU_LIEM", "LG R&D Keangnam", "Tầng 32 Keangnam Landmark 72, đường Phạm Hùng", 21.0168, 105.7838),
    ("OFF_TCB_HN", "Techcombank", "HN_CUA_NAM", "Hội sở Techcombank Quang Trung", "Số 6 Quang Trung", 21.0235, 105.8492),
    ("OFF_MISA_HN", "MISA", "HN_XUAN_DINH", "Tòa nhà MISA Ngoại Giao Đoàn", "Lô N03-T1 Khu Ngoại Giao Đoàn", 21.0652, 105.7955),
    ("OFF_CMC_HN", "CMC", "HN_CAU_GIAY", "CMC Tower Duy Tân", "Số 11 Duy Tân", 21.0312, 105.7828),
    ("OFF_NASHTECH_HN", "NashTech", "HN_CAU_GIAY", "NashTech HITC", "Tòa nhà HITC, số 239 Xuân Thủy", 21.0368, 105.7845),
    ("OFF_SUN_HN", "Sun*", "HN_TU_LIEM", "Sun* Studio Keangnam", "Tầng 13 Keangnam Landmark 72, đường Phạm Hùng", 21.0168, 105.7838),
    ("OFF_ONEMOUNT_HN", "One Mount", "HN_VINH_TUY", "One Mount Times City", "Tòa T26 Times City, số 458 Minh Khai", 20.9955, 105.8678),
    ("OFF_MB_HN", "MB Bank", "HN_YEN_HOA", "MB Grand Tower", "Số 18 Lê Văn Lương", 21.0082, 105.8035),
    ("OFF_DOLPHIN_HN", "Dolphin Tech", "HN_CAU_GIAY", "Dolphin Center PVI", "Tòa nhà PVI, số 1 Phạm Văn Bạch", 21.0252, 105.7892),
    ("OFF_ABB_HN", "ABB Vietnam", "HN_HOANG_LIET", "Trung tâm Kỹ thuật ABB", "Km9 Quốc lộ 1A, đường Giải Phóng", 20.9632, 105.8415),
    ("OFF_SIEMENS_HN", "Siemens", "HN_O_CHO_DUA", "Siemens Hà Nội Horison", "Tòa nhà Horison, số 40 Cát Linh", 21.0285, 105.8295),
    ("OFF_CANON_HN", "Canon VN", "HN_THIEN_LOC", "Nhà máy Canon Bắc Thăng Long", "Lô A1 Khu công nghiệp Bắc Thăng Long", 21.1248, 105.7768),
    ("OFF_MOMO_HN", "MoMo", "HN_CUA_NAM", "Văn phòng MoMo Hà Nội", "Số 83B Lý Thường Kiệt", 21.0248, 105.8435),
    ("OFF_BASE_HN", "Base.vn", "HN_NGHIA_DO", "Văn phòng Base.vn", "Số 106 Hoàng Quốc Việt", 21.0462, 105.7945),
    ("OFF_KPMG_HN", "KPMG Vietnam", "HN_TU_LIEM", "KPMG Keangnam", "Tầng 46 Keangnam Landmark 72, đường Phạm Hùng", 21.0168, 105.7838),

    # TP. Hồ Chí Minh
    ("OFF_FPT_HCM", "FPT Software", "HCM_TANG_NHON_PHU", "FPT F-Town Sài Gòn", "Lô T2 Đường D1, Khu Công nghệ cao SHTP", 10.8452, 106.7948),
    ("OFF_VNG_HCM", "VNG", "HCM_TAN_THUAN", "VNG Campus Tân Thuận", "Lô Z06 Đường số 13, Khu chế xuất Tân Thuận", 10.7548, 106.7368),
    ("OFF_SHOPEE_HCM", "Shopee VN", "HCM_BEN_THANH", "Shopee Saigon Centre", "Tháp 2 Saigon Centre, số 67 Lê Lợi", 10.7732, 106.7005),
    ("OFF_BOSCH_HCM", "Bosch VN", "HCM_TAN_BINH", "Bosch R&D Center E.Town", "Tòa nhà E.Town 2, số 364 Cộng Hòa", 10.8018, 106.6418),
    ("OFF_TCB_HCM", "Techcombank", "HCM_SAI_GON", "Techcombank Lim Tower", "Số 9-11 Tôn Đức Thắng", 10.7822, 106.7052),
    ("OFF_CMC_HCM", "CMC", "HCM_TAN_THUAN", "CMC Creative Space TP.HCM", "Đường số 19, Khu chế xuất Tân Thuận", 10.7535, 106.7385),
    ("OFF_NASHTECH_HCM", "NashTech", "HCM_TAN_BINH", "NashTech E.Town Cộng Hòa", "Tòa nhà E.Town 1, số 364 Cộng Hòa", 10.8015, 106.6422),
    ("OFF_MOMO_HCM", "MoMo", "HCM_TAN_MY", "Trụ sở MoMo Phú Mỹ Hưng", "Tòa nhà Phú Mỹ Hưng, số 8 Hoàng Văn Thái", 10.7292, 106.7218),
    ("OFF_SIEMENS_HCM", "Siemens", "HCM_SAI_GON", "Siemens Deutsches Haus", "Số 33 Lê Duẩn", 10.7825, 106.7008),
]

# 5. Danh mục 4 Tiêu chí Quyết định Chuẩn (Mặc định AHP: 40% - 30% - 20% - 10%)
CRITERIA: List[Tuple[str, int, str, str, str, str, float, str, str]] = [
    (
        "C1",
        1,
        "Độ đáp ứng Kỹ năng yêu cầu",
        "Kỹ năng",
        "BENEFIT",
        "Điểm (0-100)",
        0.40,
        "Tỷ lệ phần trăm tổng trọng số kỹ năng yêu cầu của tin tuyển dụng mà sinh viên đã tích chọn Có (bắt buộc = 2, ưu tiên = 1).",
        "C1 = 100 * (Tổng trọng số kỹ năng yêu cầu đã tích) / (Tổng trọng số kỹ năng yêu cầu); tin không yêu cầu kỹ năng nhận 100."
    ),
    (
        "C2",
        2,
        "Mức Lương Trung bình của Vị trí",
        "Lương",
        "BENEFIT",
        "Triệu đồng/tháng",
        0.30,
        "Trung bình cộng giữa mức lương thấp nhất và mức lương cao nhất của tin tuyển dụng.",
        "C2 = (salary_min + salary_max) / 2"
    ),
    (
        "C3",
        3,
        "Khoảng cách Di chuyển Một chiều",
        "Khoảng cách",
        "COST",
        "km",
        0.20,
        "Tiêu chí CHI PHÍ (càng nhỏ càng tốt): khoảng cách ước tính 1 chiều (Haversine * 1.25) cho Onsite/Hybrid; bằng 0 km đối với việc Remote.",
        "C3 = d_km (Onsite/Hybrid) hoặc 0 (Remote)"
    ),
    (
        "C4",
        4,
        "Độ phù hợp Hồ sơ (Ngành, KN, Ngoại ngữ, GPA)",
        "Hồ sơ",
        "BENEFIT",
        "Điểm (0-10)",
        0.10,
        "Tổng hợp theo công thức: 0.20*Ngoại ngữ + 0.25*Kinh nghiệm + 0.15*GPA + 0.40*Ngành trên thang điểm 10.",
        "C4 = 0.20*NN + 0.25*KN + 0.15*GPA + 0.40*Ngành (CNTT HUST=10, TĐH=8, Trái ngành=4 cho việc CNTT; đảo 10/8 cho việc TĐH)"
    ),
]


def build_jobs_catalog() -> List[Dict[str, Any]]:
    """
    Sinh bộ dữ liệu việc làm phong phú (~145 việc làm) phủ cả Hà Nội & TP.HCM,
    đầy đủ 3 nhóm lĩnh vực ('IT', 'AUTOMATION', 'OTHER') và 3 hình thức ('Onsite', 'Hybrid', 'Remote').
    """
    templates = [
        # --- Nhóm việc CNTT (job_field = 'IT') tại Hà Nội & TP.HCM ---
        {
            "title": "Fresher Software Engineer (Python / Backend & AI)",
            "job_field": "IT",
            "target_major": "IT1",
            "level": "Fresher",
            "offices": ["OFF_FPT_CG", "OFF_FPTSMART_CG", "OFF_VNG_HN", "OFF_VINBIGDATA_HN", "OFF_FPT_HCM", "OFF_VNG_HCM"],
            "salary_range": (12.0, 19.0),
            "min_gpa": 2.7,
            "min_eng": 3,
            "min_exp": 2,
            "work_modes": ["Hybrid", "Onsite", "Remote", "Hybrid", "Remote", "Hybrid"],
            "skills": [
                ("Python", 2.0, 1),
                ("SQL & Cơ sở dữ liệu", 2.0, 1),
                ("FastAPI / Django", 1.0, 0),
                ("Docker & Containerization", 1.0, 0),
                ("Git / GitHub / GitLab CI", 2.0, 1),
                ("Tiếng Anh Giao tiếp & Đọc hiểu Tài liệu", 1.0, 0),
            ],
            "desc": "Phát triển dịch vụ Backend Python (FastAPI/Django) và tích hợp mô hình AI/Data cho sản phẩm số quy mô lớn.",
        },
        {
            "title": "Fresher AI / Machine Learning Engineer (NLP & GenAI)",
            "job_field": "IT",
            "target_major": "IT-E10",
            "level": "Fresher",
            "offices": ["OFF_FPTSMART_CG", "OFF_VNG_HN", "OFF_VINBIGDATA_HN", "OFF_VIETTEL_CG", "OFF_MOMO_HCM", "OFF_VNG_HCM"],
            "salary_range": (15.0, 25.0),
            "min_gpa": 3.0,
            "min_eng": 4,
            "min_exp": 3,
            "work_modes": ["Hybrid", "Hybrid", "Onsite", "Onsite", "Remote", "Hybrid"],
            "skills": [
                ("Python", 2.0, 1),
                ("Machine Learning (Scikit-learn/XGBoost)", 2.0, 1),
                ("Deep Learning (PyTorch / TensorFlow)", 2.0, 1),
                ("Xử lý Ngôn ngữ Tự nhiên (NLP / LLM / RAG)", 1.0, 0),
                ("Phân tích Dữ liệu (Pandas / NumPy)", 1.0, 0),
                ("MLOps (MLflow / Docker for AI)", 1.0, 0),
            ],
            "desc": "Nghiên cứu và triển khai các mô hình Ngôn ngữ lớn (LLM), hệ thống RAG và trợ lý ảo thông minh.",
        },
        {
            "title": "Fresher Backend Engineer (Java Spring Boot)",
            "job_field": "IT",
            "target_major": "IT2",
            "level": "Fresher",
            "offices": ["OFF_VIETTEL_CG", "OFF_TCB_HN", "OFF_MB_HN", "OFF_FPT_CG", "OFF_CMC_HN", "OFF_TCB_HCM", "OFF_CMC_HCM"],
            "salary_range": (12.0, 19.0),
            "min_gpa": 2.7,
            "min_eng": 3,
            "min_exp": 2,
            "work_modes": ["Onsite", "Hybrid", "Onsite", "Hybrid", "Remote", "Hybrid", "Remote"],
            "skills": [
                ("Java", 2.0, 1),
                ("Spring Boot", 2.0, 1),
                ("SQL & Cơ sở dữ liệu", 2.0, 1),
                ("Lập trình Hướng đối tượng (OOP)", 2.0, 1),
                ("RESTful API / GraphQL", 1.0, 0),
                ("Docker & Containerization", 1.0, 0),
            ],
            "desc": "Xây dựng hệ thống Core Banking & Microservices hiệu năng cao bằng Java Spring Boot.",
        },
        {
            "title": "Junior Distributed Systems Engineer (Golang)",
            "job_field": "IT",
            "target_major": "IT1",
            "level": "Junior",
            "offices": ["OFF_SHOPEE_HN", "OFF_ONEMOUNT_HN", "OFF_MOMO_HN", "OFF_SHOPEE_HCM", "OFF_VNG_HCM"],
            "salary_range": (17.0, 27.0),
            "min_gpa": 3.0,
            "min_eng": 4,
            "min_exp": 6,
            "work_modes": ["Hybrid", "Hybrid", "Remote", "Hybrid", "Remote"],
            "skills": [
                ("Golang", 2.0, 1),
                ("Cấu trúc dữ liệu & Giải thuật", 2.0, 1),
                ("SQL & Cơ sở dữ liệu", 2.0, 1),
                ("Redis / Elasticsearch / Message Queue", 1.0, 0),
                ("Microservices Architecture", 1.0, 0),
                ("Docker & Containerization", 1.0, 0),
            ],
            "desc": "Phát triển các phân hệ chịu tải hàng chục nghìn request/giây cho thương mại điện tử và ví điện tử.",
        },
        {
            "title": "Fresher Frontend / Fullstack Developer (React & TypeScript)",
            "job_field": "IT",
            "target_major": "IT2",
            "level": "Fresher",
            "offices": ["OFF_BASE_HN", "OFF_SUN_HN", "OFF_MISA_HN", "OFF_NASHTECH_HN", "OFF_FPT_HL", "OFF_NASHTECH_HCM"],
            "salary_range": (10.5, 17.5),
            "min_gpa": 2.5,
            "min_eng": 3,
            "min_exp": 2,
            "work_modes": ["Hybrid", "Hybrid", "Onsite", "Remote", "Remote", "Remote"],
            "skills": [
                ("JavaScript / TypeScript", 2.0, 1),
                ("React.js / Next.js", 2.0, 1),
                ("HTML5 / CSS3 / Tailwind", 2.0, 1),
                ("Node.js / Express / NestJS", 1.0, 0),
                ("RESTful API / GraphQL", 1.0, 0),
                ("Git / GitHub / GitLab CI", 1.0, 0),
            ],
            "desc": "Xây dựng giao diện Web App hiện đại với React/Next.js, tối ưu hiệu năng và trải nghiệm người dùng.",
        },
        {
            "title": "Fresher Data Scientist / Data Engineer",
            "job_field": "IT",
            "target_major": "IT-E10",
            "level": "Fresher",
            "offices": ["OFF_TCB_HN", "OFF_ONEMOUNT_HN", "OFF_VIETTEL_CG", "OFF_FPT_CG", "OFF_SHOPEE_HCM", "OFF_MOMO_HCM"],
            "salary_range": (13.5, 22.0),
            "min_gpa": 2.9,
            "min_eng": 4,
            "min_exp": 3,
            "work_modes": ["Hybrid", "Hybrid", "Onsite", "Hybrid", "Onsite", "Remote"],
            "skills": [
                ("Python", 2.0, 1),
                ("SQL & Cơ sở dữ liệu", 2.0, 1),
                ("Phân tích Dữ liệu (Pandas / NumPy)", 2.0, 1),
                ("Apache Spark / Kafka / Airflow", 1.0, 0),
                ("Xác suất Thống kê & Tối ưu hóa", 1.0, 0),
                ("Power BI / Tableau", 1.0, 0),
            ],
            "desc": "Xây dựng Data Lakehouse, đường ống ETL và các mô hình phân tích dữ liệu lớn phục vụ ra quyết định.",
        },
        {
            "title": "Fresher DevOps & Cloud Engineer",
            "job_field": "IT",
            "target_major": "IT-E7",
            "level": "Fresher",
            "offices": ["OFF_FPTSMART_CG", "OFF_CMC_HN", "OFF_VIETTEL_CG", "OFF_NASHTECH_HCM"],
            "salary_range": (13.0, 21.0),
            "min_gpa": 2.7,
            "min_eng": 4,
            "min_exp": 3,
            "work_modes": ["Hybrid", "Remote", "Onsite", "Remote"],
            "skills": [
                ("Linux / Shell Scripting", 2.0, 1),
                ("Docker & Containerization", 2.0, 1),
                ("CI/CD Pipelines (Jenkins / GitHub Actions)", 2.0, 1),
                ("Kubernetes (K8s)", 1.0, 0),
                ("AWS / Google Cloud / Azure", 1.0, 0),
            ],
            "desc": "Tự động hóa triển khai CI/CD, vận hành Kubernetes cluster và hạ tầng Cloud đa vùng.",
        },
        {
            "title": "Fresher Cyber Security & AppSec Engineer",
            "job_field": "IT",
            "target_major": "IT-E15",
            "level": "Fresher",
            "offices": ["OFF_VIETTEL_CG", "OFF_TCB_HN", "OFF_MB_HN", "OFF_FPT_CG"],
            "salary_range": (13.5, 22.0),
            "min_gpa": 2.8,
            "min_eng": 4,
            "min_exp": 2,
            "work_modes": ["Onsite", "Onsite", "Onsite", "Hybrid"],
            "skills": [
                ("An toàn thông tin (Cybersecurity / Pentest)", 2.0, 1),
                ("Linux / Shell Scripting", 2.0, 1),
                ("Python", 2.0, 1),
                ("Git / GitHub / GitLab CI", 1.0, 0),
                ("Tiếng Anh Giao tiếp & Đọc hiểu Tài liệu", 1.0, 0),
            ],
            "desc": "Kiểm thử xâm nhập ứng dụng (Pentest), đánh giá an toàn mã nguồn và giám sát SOC.",
        },
        {
            "title": "Fresher Bridge Software Engineer (BrSE / Japan IT)",
            "job_field": "IT",
            "target_major": "IT-E6",
            "level": "Fresher",
            "offices": ["OFF_FPT_CG", "OFF_FPT_HL", "OFF_SUN_HN", "OFF_CMC_HN", "OFF_FPT_HCM"],
            "salary_range": (15.0, 24.0),
            "min_gpa": 2.6,
            "min_eng": 3,
            "min_exp": 2,
            "work_modes": ["Onsite", "Hybrid", "Hybrid", "Remote", "Remote"],
            "skills": [
                ("Tiếng Nhật (JLPT N3 / N2)", 2.0, 1),
                ("SQL & Cơ sở dữ liệu", 2.0, 1),
                ("Lập trình Hướng đối tượng (OOP)", 2.0, 1),
                ("Phân tích Nghiệp vụ (Business Analysis / UML / BPMN)", 1.0, 0),
                ("Làm việc nhóm & Giao tiếp Kỹ thuật", 1.0, 0),
            ],
            "desc": "Kỹ sư cầu nối trao đổi yêu cầu nghiệp vụ và thiết kế kỹ thuật trực tiếp với khách hàng Nhật Bản.",
        },
        {
            "title": "Fresher Mobile & Automation QA Engineer",
            "job_field": "IT",
            "target_major": "IT2",
            "level": "Fresher",
            "offices": ["OFF_SAMSUNG_HN", "OFF_MISA_HN", "OFF_NASHTECH_HN", "OFF_BOSCH_HCM", "OFF_FPT_HCM"],
            "salary_range": (9.5, 15.5),
            "min_gpa": 2.5,
            "min_eng": 3,
            "min_exp": 0,
            "work_modes": ["Onsite", "Hybrid", "Hybrid", "Hybrid", "Remote"],
            "skills": [
                ("Automated Testing / Selenium", 2.0, 1),
                ("SQL & Cơ sở dữ liệu", 2.0, 1),
                ("Python", 1.0, 0),
                ("Tiếng Anh Giao tiếp & Đọc hiểu Tài liệu", 1.0, 0),
                ("Giải quyết vấn đề & Tư duy phản biện", 1.0, 0),
            ],
            "desc": "Xây dựng kịch bản kiểm thử tự động (Automation Test) đảm bảo chất lượng phần mềm trước khi phát hành.",
        },
        {
            "title": "Thực tập sinh Tài năng CNTT (IT Trainee - Không yêu cầu KN/Kỹ năng cứng)",
            "job_field": "IT",
            "target_major": "IT1",
            "level": "Intern",
            "offices": ["OFF_FPT_CG", "OFF_FPT_HCM"],
            "salary_range": (5.0, 8.0),
            "min_gpa": 2.5,
            "min_eng": 3,
            "min_exp": 0,
            "work_modes": ["Hybrid", "Remote"],
            "skills": [],  # Tin mẫu kiểm chứng quy tắc: tin không yêu cầu kỹ năng nhận 100 điểm C1
            "desc": "Chương trình đào tạo tân binh CNTT toàn diện từ con số 0 dành cho sinh viên mới tốt nghiệp.",
        },

        # --- Nhóm việc Tự động hóa & Nhúng / Vi mạch (job_field = 'AUTOMATION') ---
        {
            "title": "Fresher Embedded Firmware & Automotive Engineer",
            "job_field": "AUTOMATION",
            "target_major": "ET1",
            "level": "Fresher",
            "offices": ["OFF_BOSCH_HN", "OFF_LG_HN", "OFF_SAMSUNG_HN", "OFF_VHT_HL", "OFF_BOSCH_HCM"],
            "salary_range": (12.0, 19.5),
            "min_gpa": 2.7,
            "min_eng": 3,
            "min_exp": 2,
            "work_modes": ["Onsite", "Onsite", "Onsite", "Onsite", "Hybrid"],
            "skills": [
                ("C / C++", 2.0, 1),
                ("Vi điều khiển (STM32 / ARM / ESP32)", 2.0, 1),
                ("RTOS / Embedded Linux", 1.0, 0),
                ("Giao thức Công nghiệp (CAN / Modbus / MQTT)", 1.0, 0),
                ("Tiếng Anh Giao tiếp & Đọc hiểu Tài liệu", 1.0, 0),
            ],
            "desc": "Lập trình phần mềm nhúng Firmware, AUTOSAR và hệ thống điều khiển điện tử trên ô tô thông minh.",
        },
        {
            "title": "Fresher VLSI / IC Design & FPGA Engineer",
            "job_field": "AUTOMATION",
            "target_major": "ET1",
            "level": "Fresher",
            "offices": ["OFF_DOLPHIN_HN", "OFF_FPTSEMI_CG", "OFF_VHT_CG", "OFF_SAMSUNG_HN"],
            "salary_range": (13.5, 22.5),
            "min_gpa": 3.0,
            "min_eng": 4,
            "min_exp": 2,
            "work_modes": ["Onsite", "Onsite", "Onsite", "Onsite"],
            "skills": [
                ("Thiết kế Vi mạch (Verilog / VHDL / FPGA)", 2.0, 1),
                ("C / C++", 2.0, 1),
                ("Linux / Shell Scripting", 1.0, 0),
                ("Thiết kế Mạch PCB (Altium / OrCAD)", 1.0, 0),
                ("Tiếng Anh Giao tiếp & Đọc hiểu Tài liệu", 2.0, 1),
            ],
            "desc": "Thiết kế RTL, kiểm thử xác thực vi mạch bán dẫn (ASIC/SoC Verification) và lập trình FPGA.",
        },
        {
            "title": "Kỹ sư Điều khiển Tự động hóa & Robot Công nghiệp (PLC / SCADA / ROS)",
            "job_field": "AUTOMATION",
            "target_major": "EE2",
            "level": "Fresher",
            "offices": ["OFF_SIEMENS_HN", "OFF_ABB_HN", "OFF_CANON_HN", "OFF_VHT_HL", "OFF_SIEMENS_HCM"],
            "salary_range": (11.5, 18.5),
            "min_gpa": 2.7,
            "min_eng": 3,
            "min_exp": 2,
            "work_modes": ["Onsite", "Onsite", "Onsite", "Onsite", "Hybrid"],
            "skills": [
                ("PLC / SCADA / HMI (Siemens / Mitsubishi)", 2.0, 1),
                ("Giao thức Công nghiệp (CAN / Modbus / MQTT)", 2.0, 1),
                ("MATLAB / Simulink", 1.0, 0),
                ("ROS / Robot Điều khiển Chuyển động", 1.0, 0),
                ("C / C++", 1.0, 0),
            ],
            "desc": "Thiết kế hệ thống điều khiển tự động PLC Siemens/ABB, giám sát SCADA và tích hợp robot nhà máy thông minh.",
        },

        # --- Nhóm việc Khác: Cơ điện tử, BA/ERP, Quản trị sản phẩm & Phân tích kinh doanh (job_field = 'OTHER') ---
        {
            "title": "Kỹ sư Thiết kế Cơ điện tử & Tự động hóa Sản xuất (R&D Mechatronics)",
            "job_field": "OTHER",
            "target_major": "ME1",
            "level": "Fresher",
            "offices": ["OFF_CANON_HN", "OFF_ABB_HN", "OFF_SAMSUNG_HN"],
            "salary_range": (11.0, 17.5),
            "min_gpa": 2.6,
            "min_eng": 3,
            "min_exp": 2,
            "work_modes": ["Onsite", "Onsite", "Onsite"],
            "skills": [
                ("CAD / CAM / SolidWorks / AutoCAD", 2.0, 1),
                ("PLC / SCADA / HMI (Siemens / Mitsubishi)", 2.0, 1),
                ("ROS / Robot Điều khiển Chuyển động", 1.0, 0),
                ("Giải quyết vấn đề & Tư duy phản biện", 1.0, 0),
            ],
            "desc": "Thiết kế mô hình cơ khí 3D trên SolidWorks và tích hợp hệ thống chấp hành cơ điện tử.",
        },
        {
            "title": "Fresher Business Analyst & ERP Consultant (BA / SAP / Product)",
            "job_field": "OTHER",
            "target_major": "EM2",
            "level": "Fresher",
            "offices": ["OFF_KPMG_HN", "OFF_TCB_HN", "OFF_MISA_HN", "OFF_BASE_HN", "OFF_SHOPEE_HCM"],
            "salary_range": (11.0, 18.0),
            "min_gpa": 2.8,
            "min_eng": 4,
            "min_exp": 2,
            "work_modes": ["Hybrid", "Hybrid", "Onsite", "Hybrid", "Remote"],
            "skills": [
                ("Phân tích Nghiệp vụ (Business Analysis / UML / BPMN)", 2.0, 1),
                ("SQL & Cơ sở dữ liệu", 2.0, 1),
                ("Quản lý Sản phẩm (Product Management / Agile Scrum)", 1.0, 0),
                ("Power BI / Tableau", 1.0, 0),
                ("Thuyết trình & Viết báo cáo chuyên nghiệp", 2.0, 1),
            ],
            "desc": "Phân tích quy trình nghiệp vụ doanh nghiệp, viết tài liệu SRS/User Story và tư vấn giải pháp chuyển đổi số.",
        },
        {
            "title": "Chuyên viên Mô hình hóa Định lượng & Phân tích Rủi ro (Quantitative Analyst)",
            "job_field": "OTHER",
            "target_major": "MI1",
            "level": "Fresher",
            "offices": ["OFF_TCB_HN", "OFF_MB_HN", "OFF_TCB_HCM"],
            "salary_range": (14.0, 22.0),
            "min_gpa": 3.0,
            "min_eng": 4,
            "min_exp": 2,
            "work_modes": ["Hybrid", "Onsite", "Remote"],
            "skills": [
                ("Xác suất Thống kê & Tối ưu hóa", 2.0, 1),
                ("Python", 2.0, 1),
                ("SQL & Cơ sở dữ liệu", 2.0, 1),
                ("R / Thống kê ứng dụng", 1.0, 0),
                ("Phân tích Tài chính & Rủi ro (FinTech / Credit Scoring)", 1.0, 0),
            ],
            "desc": "Xây dựng mô hình toán thống kê đánh giá rủi ro tín dụng và tối ưu hóa danh mục tài chính.",
        },
    ]

    rng = random.Random(2026)
    jobs_list: List[Dict[str, Any]] = []
    counter = 1

    for tpl in templates:
        for idx, off_code in enumerate(tpl["offices"]):
            levels = [tpl["level"]]
            if idx == 0 and tpl["level"] == "Fresher":
                levels.append("Junior")
            elif idx == 1 and tpl["level"] == "Fresher":
                levels.append("Intern")

            for lv in levels:
                s_min, s_max = tpl["salary_range"]
                gpa = tpl["min_gpa"]
                eng = tpl["min_eng"]
                exp = tpl["min_exp"]

                if lv == "Intern":
                    s_min = round(max(4.5, s_min * 0.45), 1)
                    s_max = round(max(7.5, s_max * 0.50), 1)
                    gpa = round(max(2.3, gpa - 0.2), 2)
                    exp = 0
                elif lv == "Junior":
                    s_min = round(s_min * 1.25 + rng.uniform(0.0, 1.0), 1)
                    s_max = round(s_max * 1.30 + rng.uniform(0.0, 1.5), 1)
                    gpa = round(min(3.3, gpa + 0.1), 2)
                    exp = max(6, exp + 4)
                else:
                    s_min = round(s_min + rng.uniform(-0.5, 1.0), 1)
                    s_max = round(s_max + rng.uniform(0.0, 1.5), 1)

                title = tpl["title"]
                if lv == "Intern" and "Fresher" in title:
                    title = title.replace("Fresher", "Thực tập sinh (Intern)")
                elif lv == "Junior" and "Fresher" in title:
                    title = title.replace("Fresher", "Junior")

                w_mode = tpl["work_modes"][idx % len(tpl["work_modes"])]
                job_code = f"JOB-{counter:03d}"
                counter += 1

                jobs_list.append({
                    "job_code": job_code,
                    "office_code": off_code,
                    "target_major_code": tpl["target_major"],
                    "job_field": tpl["job_field"],
                    "title": title,
                    "level": lv,
                    "salary_min": s_min,
                    "salary_max": s_max,
                    "min_gpa": gpa,
                    "min_english_tier": eng,
                    "min_exp_months": exp,
                    "work_mode": w_mode,
                    "slots": rng.randint(2, 6),
                    "description": tpl["desc"],
                    "benefits_summary": "Lương tháng 13, bảo hiểm sức khỏe toàn diện, đào tạo Mentorship 1-1 cho sinh viên mới tốt nghiệp.",
                    "skills": tpl["skills"],
                })

    return jobs_list


# 6. Danh sách 10 Hồ sơ Sinh viên Mẫu Phát hành (is_sample = 1)
# Hồ sơ #1 dùng đúng địa chỉ chuẩn trong Báo cáo: 319 Tây Sơn, Phường Kim Liên (KV Ngã Tư Sở cũ) -> FPT Tower, 10 Phạm Văn Bạch, Phường Cầu Giấy
SAMPLE_STUDENTS: List[Dict[str, Any]] = [
    {
        "student_code": "20215001",
        "full_name": "Nguyễn Minh Quân (CNTT KHMT - 319 Tây Sơn, P. Kim Liên)",
        "major_code": "IT1",
        "gpa": 3.45,
        "english_tier": 5,
        "english_cert": "IELTS 7.0",
        "internship_months": 6,
        "province_code": "HN",
        "ward_code": "HN_KIM_LIEN",
        "street_address": "Số 319 Tây Sơn (khu vực Ngã Tư Sở cũ)",
        "min_expected_salary": 12.0,
        "max_radius_km": 25.0,
        "preferred_work_mode": "Any",
        "career_goal": "Ứng tuyển Kỹ sư Phần mềm Python / AI / Machine Learning tại các doanh nghiệp công nghệ tại Hà Nội.",
        "persona_preset": "default_40_30_20_10",
        "skills": [
            "Python",
            "Machine Learning (Scikit-learn/XGBoost)",
            "Deep Learning (PyTorch / TensorFlow)",
            "Xử lý Ngôn ngữ Tự nhiên (NLP / LLM / RAG)",
            "Phân tích Dữ liệu (Pandas / NumPy)",
            "SQL & Cơ sở dữ liệu",
            "FastAPI / Django",
            "Docker & Containerization",
            "Git / GitHub / GitLab CI",
            "Xác suất Thống kê & Tối ưu hóa",
            "Tiếng Anh Giao tiếp & Đọc hiểu Tài liệu",
        ],
    },
    {
        "student_code": "20215108",
        "full_name": "Trần Hoàng Nam (Kỹ thuật Máy tính - P. Bạch Mai, Bách Khoa)",
        "major_code": "IT2",
        "gpa": 3.18,
        "english_tier": 4,
        "english_cert": "TOEIC 750",
        "internship_months": 6,
        "province_code": "HN",
        "ward_code": "HN_BACH_MAI",
        "street_address": "Số 42 Tạ Quang Bửu",
        "min_expected_salary": 12.0,
        "max_radius_km": 20.0,
        "preferred_work_mode": "Any",
        "career_goal": "Phát triển hệ thống Backend Java Spring Boot / Golang cho Ngân hàng số và Tập đoàn lớn.",
        "persona_preset": "income_focused",
        "skills": [
            "Java",
            "Spring Boot",
            "Golang",
            "SQL & Cơ sở dữ liệu",
            "Cấu trúc dữ liệu & Giải thuật",
            "Lập trình Hướng đối tượng (OOP)",
            "RESTful API / GraphQL",
            "Docker & Containerization",
            "Redis / Elasticsearch / Message Queue",
            "Git / GitHub / GitLab CI",
            "Tiếng Anh Giao tiếp & Đọc hiểu Tài liệu",
        ],
    },
    {
        "student_code": "20215234",
        "full_name": "Lê Thu Hà (Global ICT - Frontend React, P. Cầu Giấy)",
        "major_code": "IT-E7",
        "gpa": 3.05,
        "english_tier": 4,
        "english_cert": "IELTS 6.5",
        "internship_months": 4,
        "province_code": "HN",
        "ward_code": "HN_CAU_GIAY",
        "street_address": "Ngõ 76 Duy Tân",
        "min_expected_salary": 11.0,
        "max_radius_km": 15.0,
        "preferred_work_mode": "Any",
        "career_goal": "Phát triển sản phẩm Web Frontend / Fullstack với React.js, Next.js và TypeScript gần nơi ở.",
        "persona_preset": "near_home_focused",
        "skills": [
            "JavaScript / TypeScript",
            "React.js / Next.js",
            "HTML5 / CSS3 / Tailwind",
            "Node.js / Express / NestJS",
            "RESTful API / GraphQL",
            "SQL & Cơ sở dữ liệu",
            "Git / GitHub / GitLab CI",
            "UI/UX Design & Figma Prototyping",
            "Tiếng Anh Giao tiếp & Đọc hiểu Tài liệu",
        ],
    },
    {
        "student_code": "20215312",
        "full_name": "Phạm Đức Anh (CNTT Việt-Nhật IT-E6 - Định hướng BrSE)",
        "major_code": "IT-E6",
        "gpa": 3.12,
        "english_tier": 3,
        "english_cert": "JLPT N2 & TOEIC 600",
        "internship_months": 4,
        "province_code": "HN",
        "ward_code": "HN_TU_LIEM",
        "street_address": "Khu đô thị Mỹ Đình 1",
        "min_expected_salary": 13.0,
        "max_radius_km": 35.0,
        "preferred_work_mode": "Any",
        "career_goal": "Trở thành Kỹ sư cầu nối (BrSE) làm việc với khách hàng Nhật Bản tại Hà Nội hoặc Hòa Lạc.",
        "persona_preset": "default_40_30_20_10",
        "skills": [
            "Tiếng Nhật (JLPT N3 / N2)",
            "Java",
            "SQL & Cơ sở dữ liệu",
            "Lập trình Hướng đối tượng (OOP)",
            "Phân tích Nghiệp vụ (Business Analysis / UML / BPMN)",
            "Làm việc nhóm & Giao tiếp Kỹ thuật",
            "Git / GitHub / GitLab CI",
        ],
    },
    {
        "student_code": "20213290",
        "full_name": "Đặng Quang Huy (Tự động hóa EE2 - Chuyển giao IT & Tự động hóa)",
        "major_code": "EE2",
        "gpa": 3.15,
        "english_tier": 3,
        "english_cert": "TOEIC 630",
        "internship_months": 3,
        "province_code": "HN",
        "ward_code": "HN_KHUONG_DINH",
        "street_address": "Số 88 Thượng Đình",
        "min_expected_salary": 10.5,
        "max_radius_km": 25.0,
        "preferred_work_mode": "Any",
        "career_goal": "Ứng tuyển Kỹ sư Tự động hóa PLC/Robotics hoặc Kỹ sư phần mềm nhúng / Python.",
        "persona_preset": "default_40_30_20_10",
        "skills": [
            "PLC / SCADA / HMI (Siemens / Mitsubishi)",
            "Giao thức Công nghiệp (CAN / Modbus / MQTT)",
            "ROS / Robot Điều khiển Chuyển động",
            "MATLAB / Simulink",
            "C / C++",
            "Vi điều khiển (STM32 / ARM / ESP32)",
            "Python",
            "SQL & Cơ sở dữ liệu",
            "Git / GitHub / GitLab CI",
            "Tiếng Anh Giao tiếp & Đọc hiểu Tài liệu",
        ],
    },
    {
        "student_code": "20213045",
        "full_name": "Vũ Quốc Khánh (Điện tử Viễn thông ET1 - Vi mạch & Nhúng)",
        "major_code": "ET1",
        "gpa": 3.32,
        "english_tier": 4,
        "english_cert": "TOEIC 740",
        "internship_months": 4,
        "province_code": "HN",
        "ward_code": "HN_YEN_HOA",
        "street_address": "Số 15 Trung Kính",
        "min_expected_salary": 12.0,
        "max_radius_km": 30.0,
        "preferred_work_mode": "Any",
        "career_goal": "Thiết kế vi mạch bán dẫn VLSI/FPGA và phần mềm nhúng tại các trung tâm R&D.",
        "persona_preset": "skill_focused",
        "skills": [
            "Thiết kế Vi mạch (Verilog / VHDL / FPGA)",
            "C / C++",
            "Vi điều khiển (STM32 / ARM / ESP32)",
            "RTOS / Embedded Linux",
            "Thiết kế Mạch PCB (Altium / OrCAD)",
            "Linux / Shell Scripting",
            "Tiếng Anh Giao tiếp & Đọc hiểu Tài liệu",
        ],
    },
    {
        "student_code": "20216019",
        "full_name": "Hoàng Gia Bảo (Cơ điện tử ME1 - Sinh viên Trái ngành chuyển sang IT)",
        "major_code": "ME1",
        "gpa": 3.10,
        "english_tier": 3,
        "english_cert": "TOEIC 610",
        "internship_months": 3,
        "province_code": "HN",
        "ward_code": "HN_DONG_DA",
        "street_address": "Số 102 Thái Thịnh",
        "min_expected_salary": 9.5,
        "max_radius_km": 25.0,
        "preferred_work_mode": "Any",
        "career_goal": "Sinh viên Cơ điện tử tự học lập trình Python/QA muốn so sánh cơ hội giữa đúng ngành và trái ngành sang CNTT.",
        "persona_preset": "default_40_30_20_10",
        "skills": [
            "CAD / CAM / SolidWorks / AutoCAD",
            "PLC / SCADA / HMI (Siemens / Mitsubishi)",
            "Python",
            "SQL & Cơ sở dữ liệu",
            "Automated Testing / Selenium",
            "Git / GitHub / GitLab CI",
            "Giải quyết vấn đề & Tư duy phản biện",
            "Tiếng Anh Giao tiếp & Đọc hiểu Tài liệu",
        ],
    },
    {
        "student_code": "20215880",
        "full_name": "Nguyễn Quốc Thịnh (CNTT tại Nội đô TP. Hồ Chí Minh - P. Diên Hồng)",
        "major_code": "IT1",
        "gpa": 3.28,
        "english_tier": 4,
        "english_cert": "IELTS 6.5",
        "internship_months": 4,
        "province_code": "HCM",
        "ward_code": "HCM_DIEN_HONG",
        "street_address": "Số 268 Lý Thường Kiệt",
        "min_expected_salary": 12.0,
        "max_radius_km": 25.0,
        "preferred_work_mode": "Any",
        "career_goal": "Tìm việc làm Phần mềm / Data / AI tại nội đô TP. Hồ Chí Minh và các vị trí Remote toàn quốc.",
        "persona_preset": "default_40_30_20_10",
        "skills": [
            "Python",
            "Java",
            "Spring Boot",
            "JavaScript / TypeScript",
            "React.js / Next.js",
            "HTML5 / CSS3 / Tailwind",
            "SQL & Cơ sở dữ liệu",
            "Lập trình Hướng đối tượng (OOP)",
            "Git / GitHub / GitLab CI",
            "Docker & Containerization",
            "Tiếng Anh Giao tiếp & Đọc hiểu Tài liệu",
        ],
    },
    {
        "student_code": "20215999",
        "full_name": "Phan Văn Minh (SV ở Đà Nẵng >50km - Kiểm chứng Chế độ Chỉ làm Remote)",
        "major_code": "IT-E10",
        "gpa": 3.36,
        "english_tier": 4,
        "english_cert": "TOEIC 785",
        "internship_months": 6,
        "province_code": "DN",
        "ward_code": "DN_HAI_CHAU",
        "street_address": "Số 54 Nguyễn Văn Linh",
        "min_expected_salary": 11.0,
        "max_radius_km": 30.0,
        "preferred_work_mode": "Any",
        "career_goal": "Sinh sống tại Đà Nẵng (>700km tới HN & TP.HCM), tìm kiếm công việc Remote 100% từ các công ty công nghệ lớn.",
        "persona_preset": "default_40_30_20_10",
        "skills": [
            "Python",
            "JavaScript / TypeScript",
            "React.js / Next.js",
            "HTML5 / CSS3 / Tailwind",
            "SQL & Cơ sở dữ liệu",
            "Machine Learning (Scikit-learn/XGBoost)",
            "Deep Learning (PyTorch / TensorFlow)",
            "Phân tích Dữ liệu (Pandas / NumPy)",
            "Docker & Containerization",
            "Linux / Shell Scripting",
            "CI/CD Pipelines (Jenkins / GitHub Actions)",
            "Git / GitHub / GitLab CI",
        ],
    },
    {
        "student_code": "20214115",
        "full_name": "Ngô Phương Linh (Phân tích Kinh doanh EM2 - BA & Product)",
        "major_code": "EM2",
        "gpa": 3.50,
        "english_tier": 5,
        "english_cert": "IELTS 7.0",
        "internship_months": 4,
        "province_code": "HN",
        "ward_code": "HN_BA_DINH",
        "street_address": "Số 19 Đội Cấn",
        "min_expected_salary": 11.0,
        "max_radius_km": 20.0,
        "preferred_work_mode": "Any",
        "career_goal": "Trở thành Business Analyst / ERP Consultant tại các ngân hàng và công ty tư vấn chuyển đổi số.",
        "persona_preset": "profile_focused",
        "skills": [
            "Phân tích Nghiệp vụ (Business Analysis / UML / BPMN)",
            "Quản lý Sản phẩm (Product Management / Agile Scrum)",
            "SQL & Cơ sở dữ liệu",
            "Power BI / Tableau",
            "Thuyết trình & Viết báo cáo chuyên nghiệp",
            "Excel Nâng cao & VBA",
            "Tiếng Anh Thương mại & Thuyết trình (IELTS 6.5+)",
        ],
    },
]


def backup_existing_state(db_path: Path) -> Dict[str, List[Dict[str, Any]]]:
    """
    Đọc và sao lưu dữ liệu lịch sử (dss_sessions) và các hồ sơ do người dùng tự tạo (is_sample = 0)
    trước khi nâng cấp lược đồ trên SQLite cục bộ.
    """
    backup: Dict[str, List[Dict[str, Any]]] = {"sessions": [], "custom_students": []}
    if not db_path.exists():
        return backup

    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()

        cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = {r["name"] for r in cur.fetchall()}

        if "dss_sessions" in tables:
            cur.execute("PRAGMA table_info(dss_sessions)")
            cols = {r["name"] for r in cur.fetchall()}
            cur.execute("SELECT * FROM dss_sessions ORDER BY id ASC")
            for row in cur.fetchall():
                d = dict(row)
                if "model_version" not in cols or not d.get("model_version"):
                    # Phân biệt phiên 6 tiêu chí cũ hay 4 tiêu chí mới dựa trên độ dài vector trọng số
                    try:
                        w_len = len(json.loads(d.get("weights_json", "[]")))
                    except Exception:
                        w_len = 6
                    d["model_version"] = "v1_6criteria" if w_len == 6 else "v2_4criteria"
                backup["sessions"].append(d)

        if "student_profiles" in tables:
            cur.execute("PRAGMA table_info(student_profiles)")
            sp_cols = {r["name"] for r in cur.fetchall()}
            if "is_sample" in sp_cols and "ward_code" in sp_cols:
                cur.execute("SELECT * FROM student_profiles WHERE is_sample = 0 ORDER BY id ASC")
                for row in cur.fetchall():
                    st = dict(row)
                    cur.execute("SELECT skill_id FROM student_skills WHERE student_id = ?", (st["id"],))
                    st["skill_ids"] = [r["skill_id"] for r in cur.fetchall()]
                    backup["custom_students"].append(st)

        conn.close()
    except Exception as exc:
        print(f"[Warning] Không thể đọc backup từ DB cũ: {exc}")

    return backup


def init_database(preserve_history: bool = True) -> Dict[str, Any]:
    """Nâng cấp / khởi tạo CSDL SQLite v2.0 và nạp đầy đủ dữ liệu chuẩn 3NF."""
    backup = backup_existing_state(DB_PATH) if preserve_history else {"sessions": [], "custom_students": []}

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("PRAGMA foreign_keys = OFF;")

    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        schema_sql = f.read()
    cur.executescript(schema_sql)
    cur.execute("PRAGMA foreign_keys = ON;")

    # 1. Insert 34 Provinces
    cur.executemany(
        """
        INSERT INTO provinces (code, name, region, is_major_hub, center_lat, center_lng, merged_from)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        PROVINCES_2025,
    )

    # 2. Insert Wards (126 Hà Nội + TP.HCM & các tỉnh/thành)
    cur.executemany(
        """
        INSERT INTO wards (code, province_code, name, unit_type, is_urban_core, rep_lat, rep_lng, area_note)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        ALL_WARDS_2025,
    )

    # 3. Insert Legacy Address Aliases
    cur.executemany(
        """
        INSERT INTO legacy_address_aliases (legacy_keyword, province_code, ward_code, hint_note)
        VALUES (?, ?, ?, ?)
        """,
        LEGACY_ADDRESS_ALIASES,
    )

    # 4. Insert Majors
    cur.executemany(
        """
        INSERT INTO majors (code, name, school_faculty, domain_group, description)
        VALUES (?, ?, ?, ?, ?)
        """,
        MAJORS,
    )

    # 5. Insert Skills
    skill_id_by_name: Dict[str, int] = {}
    for s_name, s_cat, s_desc in SKILLS:
        cur.execute(
            "INSERT INTO skills (name, category, description) VALUES (?, ?, ?)",
            (s_name, s_cat, s_desc),
        )
        skill_id_by_name[s_name] = int(cur.lastrowid)

    # 6. Insert Companies
    company_id_by_short: Dict[str, int] = {}
    for name, short_name, industry, size_tier, rating, website, desc in COMPANIES:
        cur.execute(
            """
            INSERT INTO companies (name, short_name, industry, size_tier, rating, website, description)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (name, short_name, industry, size_tier, rating, website, desc),
        )
        company_id_by_short[short_name] = int(cur.lastrowid)

    # 7. Insert Offices
    office_company_map: Dict[str, int] = {}
    for off_code, comp_short, ward_code, off_name, street, lat, lng in OFFICES:
        cid = company_id_by_short[comp_short]
        office_company_map[off_code] = cid
        cur.execute(
            """
            INSERT INTO offices (office_code, company_id, ward_code, office_name, street_address, latitude, longitude)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (off_code, cid, ward_code, off_name, street, lat, lng),
        )

    # 8. Precompute & Insert Ward-Office Distances (Haversine * 1.25, giữ nguyên độ chính xác số thực trước khi làm tròn)
    distance_rows: List[Tuple[str, str, float]] = []
    for w_code, _p_code, _w_name, _u_type, _urb, w_lat, w_lng, _note in ALL_WARDS_2025:
        for off_code, _c_short, _ow_code, _o_name, _street, o_lat, o_lng in OFFICES:
            d_km = haversine_road_km(w_lat, w_lng, o_lat, o_lng)
            for exact_mark in (49.9, 50.0, 50.1):
                if abs(d_km - exact_mark) < 1e-9:
                    d_km = exact_mark
            distance_rows.append((w_code, off_code, d_km))

    cur.executemany(
        "INSERT INTO ward_office_distances (ward_code, office_code, distance_km) VALUES (?, ?, ?)",
        distance_rows,
    )

    # 9. Insert Criteria (4 tiêu chí)
    cur.executemany(
        """
        INSERT INTO criteria (code, sort_order, name, short_name, type, unit, default_weight, description, formula_note)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        CRITERIA,
    )

    # 10. Insert Jobs & Job Skills
    jobs_catalog = build_jobs_catalog()
    job_skills_count = 0
    for j in jobs_catalog:
        cid = office_company_map[j["office_code"]]
        cur.execute(
            """
            INSERT INTO jobs (
                job_code, company_id, office_code, target_major_code, job_field,
                title, level, salary_min, salary_max, min_gpa, min_english_tier,
                min_exp_months, work_mode, slots, description, benefits_summary
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                j["job_code"],
                cid,
                j["office_code"],
                j["target_major_code"],
                j["job_field"],
                j["title"],
                j["level"],
                j["salary_min"],
                j["salary_max"],
                j["min_gpa"],
                j["min_english_tier"],
                j["min_exp_months"],
                j["work_mode"],
                j["slots"],
                j["description"],
                j["benefits_summary"],
            ),
        )
        job_id = int(cur.lastrowid)
        for s_name, weight, is_mand in j["skills"]:
            cur.execute(
                "INSERT INTO job_skills (job_id, skill_id, weight, is_mandatory) VALUES (?, ?, ?, ?)",
                (job_id, skill_id_by_name[s_name], float(weight), int(is_mand)),
            )
            job_skills_count += 1

    # 11. Insert Sample Students (IDs 1..10 cố định) & Restore Custom Students
    valid_student_ids = set()
    student_skills_count = 0
    for sp in SAMPLE_STUDENTS:
        cur.execute(
            """
            INSERT INTO student_profiles (
                student_code, full_name, is_sample, major_code, gpa,
                english_tier, english_cert, internship_months,
                province_code, ward_code, street_address,
                min_expected_salary, max_radius_km, preferred_work_mode,
                career_goal, persona_preset
            ) VALUES (?, ?, 1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                sp["student_code"],
                sp["full_name"],
                sp["major_code"],
                sp["gpa"],
                sp["english_tier"],
                sp["english_cert"],
                sp["internship_months"],
                sp["province_code"],
                sp["ward_code"],
                sp["street_address"],
                sp["min_expected_salary"],
                sp["max_radius_km"],
                sp["preferred_work_mode"],
                sp["career_goal"],
                sp["persona_preset"],
            ),
        )
        st_id = int(cur.lastrowid)
        valid_student_ids.add(st_id)
        for s_name in sp["skills"]:
            cur.execute(
                "INSERT INTO student_skills (student_id, skill_id) VALUES (?, ?)",
                (st_id, skill_id_by_name[s_name]),
            )
            student_skills_count += 1

    valid_ward_codes = {w[0] for w in ALL_WARDS_2025}
    valid_major_codes = {m[0] for m in MAJORS}
    valid_skill_ids = set(skill_id_by_name.values())

    for custom_st in backup["custom_students"]:
        if custom_st.get("ward_code") in valid_ward_codes and custom_st.get("major_code") in valid_major_codes:
            cur.execute(
                """
                INSERT INTO student_profiles (
                    student_code, full_name, is_sample, major_code, gpa,
                    english_tier, english_cert, internship_months,
                    province_code, ward_code, street_address,
                    min_expected_salary, max_radius_km, preferred_work_mode,
                    preferred_levels_json, career_goal, persona_preset, updated_at
                ) VALUES (?, ?, 0, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    custom_st.get("student_code"),
                    custom_st["full_name"],
                    custom_st["major_code"],
                    custom_st["gpa"],
                    custom_st["english_tier"],
                    custom_st.get("english_cert"),
                    custom_st.get("internship_months", 0),
                    custom_st.get("province_code", "HN"),
                    custom_st["ward_code"],
                    custom_st.get("street_address"),
                    custom_st.get("min_expected_salary", 10.0),
                    min(50.0, max(1.0, float(custom_st.get("max_radius_km", 25.0)))),
                    custom_st.get("preferred_work_mode", "Any"),
                    custom_st.get("preferred_levels_json", '["Intern","Fresher","Junior","Management Trainee"]'),
                    custom_st.get("career_goal", ""),
                    custom_st.get("persona_preset", "default_40_30_20_10"),
                    custom_st.get("updated_at", ""),
                ),
            )
            new_st_id = int(cur.lastrowid)
            valid_student_ids.add(new_st_id)
            for sid in custom_st.get("skill_ids", []):
                if sid in valid_skill_ids:
                    cur.execute(
                        "INSERT OR IGNORE INTO student_skills (student_id, skill_id) VALUES (?, ?)",
                        (new_st_id, sid),
                    )

    # 12. Restore Historical Consultation Sessions (dss_sessions)
    restored_sessions = 0
    for sess in backup["sessions"]:
        sid = sess.get("student_id")
        if sid not in valid_student_ids:
            sid = None
        cur.execute(
            """
            INSERT INTO dss_sessions (
                id, student_id, student_name, model_version, ahp_matrix_json,
                weights_json, lambda_max, consistency_index, consistency_ratio,
                top_results_json, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                sess["id"],
                sid,
                sess.get("student_name", "Sinh viên"),
                sess.get("model_version", "v1_6criteria"),
                sess.get("ahp_matrix_json", "[]"),
                sess.get("weights_json", "[]"),
                float(sess.get("lambda_max", 4.0)),
                float(sess.get("consistency_index", 0.0)),
                float(sess.get("consistency_ratio", 0.0)),
                sess.get("top_results_json", "[]"),
                sess.get("created_at", ""),
            ),
        )
        restored_sessions += 1

    # Kiểm tra toàn vẹn khóa ngoại ngay sau khi nâng cấp
    cur.execute("PRAGMA foreign_key_check;")
    fk_errors = cur.fetchall()
    if fk_errors:
        raise RuntimeError(f"Phát hiện lỗi khóa ngoại sau khi khởi tạo CSDL: {fk_errors}")

    conn.commit()

    # Truy vấn thử khoảng cách mẫu từ 319 Tây Sơn (Phường Kim Liên) đến FPT Tower Cầu Giấy
    cur.execute(
        "SELECT distance_km FROM ward_office_distances WHERE ward_code = 'HN_KIM_LIEN' AND office_code = 'OFF_FPT_CG'"
    )
    sample_dist = float(cur.fetchone()["distance_km"])

    summary = {
        "database_path": str(DB_PATH),
        "provinces_count": len(PROVINCES_2025),
        "wards_count": len(ALL_WARDS_2025),
        "hanoi_wards_communes_count": sum(1 for w in ALL_WARDS_2025 if w[1] == "HN"),
        "legacy_aliases_count": len(LEGACY_ADDRESS_ALIASES),
        "majors_count": len(MAJORS),
        "skills_count": len(SKILLS),
        "companies_count": len(COMPANIES),
        "offices_count": len(OFFICES),
        "ward_office_distances_count": len(distance_rows),
        "criteria_count": len(CRITERIA),
        "jobs_count": len(jobs_catalog),
        "job_skills_count": job_skills_count,
        "sample_students_count": len(SAMPLE_STUDENTS),
        "restored_sessions_count": restored_sessions,
        "sample_kim_lien_to_fpt_cg_km": round(sample_dist, 4),
    }

    with open(SEED_EXPORT_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    conn.close()
    return summary


if __name__ == "__main__":
    stats = init_database(preserve_history=True)
    print("=== NÂNG CẤP & KHỞI TẠO CSDL HUST CareerDSS v2.0 THÀNH CÔNG ===")
    for k, v in stats.items():
        print(f" - {k}: {v}")
