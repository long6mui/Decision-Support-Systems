# -*- coding: utf-8 -*-
"""
Trình sinh Báo cáo Chi tiết Đồng bộ (Single-Source Markdown + Microsoft Word .docx)
cho đề tài: HỆ TRỢ GIÚP QUYẾT ĐỊNH TÌM VIỆC LÀM CHO SINH VIÊN TỐT NGHIỆP (HUST CareerDSS v2.0)

Đảm bảo:
- Cả docs/Bao_Cao_Giua_Ky_DSS.md và docs/Bao_Cao_Giua_Ky_DSS.docx được xuất từ CÙNG MỘT nguồn nội dung
- Từ điển dữ liệu 14 bảng và số liệu ví dụ tính toán được trích xuất trực tiếp từ SQLite (schema.sql + dss_engine.py)
"""

from __future__ import annotations

import sys
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Tuple
from xml.sax.saxutils import escape

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.database.seed_data import DB_PATH, init_database
from backend.database.vn_admin_2025 import haversine_road_km
from backend.main import get_bootstrap_data
from backend.services.dss_engine import (
    get_db_connection,
    run_dss_pipeline,
    run_what_if_simulation,
)

MD_OUT_PATH = ROOT_DIR / "docs" / "Bao_Cao_Giua_Ky_DSS.md"
DOCX_OUT_PATH = ROOT_DIR / "docs" / "Bao_Cao_Giua_Ky_DSS.docx"

TABLE_DESCRIPTIONS: Dict[str, str] = {
    "provinces": "Danh mục 34 Tỉnh/Thành phố trực thuộc Trung ương (Nghị quyết 202/2025/QH15).",
    "wards": "Danh mục Xã/Phường/Đặc khu theo mô hình chính quyền 2 cấp (gồm đủ 126 xã/phường mới của Hà Nội, TP.HCM và các tỉnh).",
    "legacy_address_aliases": "Bảng ánh xạ tên Quận/Huyện/Phường cũ sang Xã/Phường mới (hỗ trợ 1 tên cũ -> nhiều phường mới để xác nhận).",
    "majors": "Danh mục chương trình đào tạo chính thức của ĐHBK Hà Nội (IT1, IT2, IT-E10, IT-E6, IT-E7, IT-E15, EE2, ET1, ME1, EM2...).",
    "skills": "Danh mục 65 kỹ năng chuyên môn, công cụ, kỹ năng mềm và ngoại ngữ.",
    "companies": "Danh mục 25 doanh nghiệp tuyển dụng lớn trong và ngoài nước.",
    "offices": "Danh mục 36 văn phòng làm việc cụ thể tại Hà Nội và TP. Hồ Chí Minh (1 doanh nghiệp có thể có nhiều văn phòng).",
    "ward_office_distances": "Bảng lưu khoảng cách một chiều giả lập (Haversine * 1.25, chưa làm tròn) theo khóa ghép (ward_code, office_code).",
    "jobs": "Danh mục tin tuyển dụng việc làm gắn với văn phòng cụ thể, lĩnh vực (IT / AUTOMATION / OTHER) và điều kiện tối thiểu.",
    "job_skills": "Bảng liên kết nhiều-nhiều giữa việc làm và kỹ năng yêu cầu (trọng số bắt buộc = 2.0, ưu tiên = 1.0).",
    "student_profiles": "Bảng lưu hồ sơ sinh viên (bao gồm cả hồ sơ mẫu is_sample=1 và hồ sơ người dùng tạo mới is_sample=0).",
    "student_skills": "Bảng liên kết nhiều-nhiều lưu các kỹ năng mà sinh viên đã tích chọn Có (trạng thái nhị phân).",
    "criteria": "Danh mục 4 tiêu chí đánh giá C1 (Kỹ năng), C2 (Lương), C3 (Khoảng cách), C4 (Hồ sơ).",
    "dss_sessions": "Bảng lưu lịch sử các phiên tư vấn quyết định, gắn nhãn phiên bản mô hình (v1_6criteria / v2_4criteria).",
}


def inspect_sqlite_schema() -> List[Dict[str, Any]]:
    """Đọc trực tiếp cấu trúc bảng, cột, PK, FK, NULL/NOT NULL và số bản ghi từ SQLite thực tế."""
    conn = get_db_connection(DB_PATH)
    cur = conn.cursor()
    ordered_tables = list(TABLE_DESCRIPTIONS.keys())
    schema_info = []

    for tbl in ordered_tables:
        cur.execute(f"SELECT COUNT(*) AS cnt FROM {tbl}")
        row_cnt = int(cur.fetchone()["cnt"])

        cur.execute(f"PRAGMA foreign_key_list({tbl})")
        fk_map = {r["from"]: f"-> {r['table']}.{r['to']}" for r in cur.fetchall()}

        cur.execute(f"PRAGMA table_info({tbl})")
        cols = []
        for c in cur.fetchall():
            col_name = c["name"]
            pk_flag = f"PK (#{c['pk']})" if int(c["pk"]) > 0 else ""
            fk_flag = fk_map.get(col_name, "")
            key_note = ", ".join(x for x in (pk_flag, fk_flag) if x) or "—"
            nullable = "NOT NULL" if int(c["notnull"]) == 1 or int(c["pk"]) > 0 else "NULLABLE"
            default_val = c["dflt_value"] if c["dflt_value"] is not None else "—"
            cols.append([col_name, c["type"] or "TEXT", nullable, key_note, str(default_val)])

        schema_info.append({
            "table": tbl,
            "row_count": row_cnt,
            "description": TABLE_DESCRIPTIONS[tbl],
            "columns": cols,
        })

    conn.close()
    return schema_info


class UnifiedDocumentBuilder:
    """Bộ tạo tài liệu kép: xuất đồng thời Markdown (.md) và Microsoft Word (.docx) từ cùng khối nội dung."""

    def __init__(self):
        self.md_lines: List[str] = []
        self.docx_parts: List[str] = []

    def add_title_banner(self, org: str, subtitle: str, title: str, tagline: str):
        self.md_lines.append(f"# {title}\n")
        self.md_lines.append(f"**{org} — {subtitle}**\n")
        self.md_lines.append(f"*{tagline}*\n\n---\n")

        self.docx_parts.append(self._w_p(org, bold=True, size_pt=13.5, color="991B1B", align="center", space_before=40, space_after=40))
        self.docx_parts.append(self._w_p(subtitle, bold=True, size_pt=14, color="1E3A8A", align="center", space_before=80, space_after=60))
        self.docx_parts.append(self._w_p(title, bold=True, size_pt=16, color="0F172A", align="center", space_before=40, space_after=60))
        self.docx_parts.append(self._w_p(tagline, italic=True, size_pt=11.5, color="475569", align="center", space_before=20, space_after=180))

    def add_h1(self, text: str):
        self.md_lines.append(f"\n## {text}\n")
        self.docx_parts.append(self._w_p(text, bold=True, size_pt=14.5, color="991B1B", align="left", space_before=220, space_after=100))

    def add_h2(self, text: str):
        self.md_lines.append(f"\n### {text}\n")
        self.docx_parts.append(self._w_p(text, bold=True, size_pt=13, color="1E3A8A", align="left", space_before=160, space_after=80))

    def add_h3(self, text: str):
        self.md_lines.append(f"\n#### {text}\n")
        self.docx_parts.append(self._w_p(text, bold=True, size_pt=12, color="0F172A", align="left", space_before=110, space_after=50))

    def add_p(self, text: str, bold: bool = False, italic: bool = False):
        if bold:
            self.md_lines.append(f"**{text}**\n")
        elif italic:
            self.md_lines.append(f"*{text}*\n")
        else:
            self.md_lines.append(f"{text}\n")
        self.docx_parts.append(self._w_p(text, bold=bold, italic=italic, size_pt=11.5))

    def add_bullets(self, items: List[str]):
        for item in items:
            self.md_lines.append(f"- {item}")
            self.docx_parts.append(self._w_p(f"• {item}", size_pt=11.5, space_before=30, space_after=50))
        self.md_lines.append("")

    def add_formula(self, latex_md: str, plain_docx: str):
        self.md_lines.append(f"\n$$\n{latex_md}\n$$\n")
        self.docx_parts.append(
            self._w_p(plain_docx, bold=True, size_pt=11, color="1E3A8A", align="center", space_before=80, space_after=80, font="Cambria Math")
        )

    def add_mermaid_and_summary(self, mermaid_code: str, docx_caption: str, docx_lines: List[str]):
        self.md_lines.append(f"\n```mermaid\n{mermaid_code.strip()}\n```\n")
        self.docx_parts.append(self._w_p(docx_caption, bold=True, italic=True, size_pt=11, color="334155", space_before=80, space_after=40))
        for line in docx_lines:
            self.docx_parts.append(self._w_p(f"  {line}", size_pt=10.5, color="1E293B", space_before=20, space_after=25, font="Consolas"))

    def add_code_block(self, lang: str, code_text: str):
        self.md_lines.append(f"\n```{lang}\n{code_text.strip()}\n```\n")
        for line in code_text.strip().splitlines():
            self.docx_parts.append(self._w_p(line, size_pt=10, color="0F172A", align="left", space_before=15, space_after=15, font="Consolas"))

    def add_table(self, headers: List[str], rows: List[List[Any]]):
        # Markdown table
        md_h = "| " + " | ".join(str(h) for h in headers) + " |"
        md_sep = "| " + " | ".join("---" for _ in headers) + " |"
        self.md_lines.append("\n" + md_h)
        self.md_lines.append(md_sep)
        for r in rows:
            escaped_cells = [str(c).replace("|", "\\|").replace("\n", " ") for c in r]
            self.md_lines.append("| " + " | ".join(escaped_cells) + " |")
        self.md_lines.append("")

        # Word XML table
        self.docx_parts.append(self._w_table(headers, rows))

    @staticmethod
    def _w_p(
        text: str,
        bold: bool = False,
        italic: bool = False,
        size_pt: float = 11.5,
        color: str = "0F172A",
        align: str = "both",
        space_before: int = 50,
        space_after: int = 80,
        font: str = "Times New Roman",
    ) -> str:
        sz = int(size_pt * 2)
        rpr = (
            f'<w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:cs="{font}"/>'
            f'<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/><w:color w:val="{color}"/>'
        )
        if bold:
            rpr += "<w:b/>"
        if italic:
            rpr += "<w:i/>"
        return (
            f"<w:p>"
            f'<w:pPr><w:spacing w:before="{space_before}" w:after="{space_after}" w:line="276" w:lineRule="auto"/><w:jc w:val="{align}"/></w:pPr>'
            f'<w:r><w:rPr>{rpr}</w:rPr><w:t xml:space="preserve">{escape(str(text))}</w:t></w:r>'
            f"</w:p>"
        )

    def _w_table(self, headers: List[str], rows: List[List[Any]]) -> str:
        xml = [
            "<w:tbl>",
            "<w:tblPr>",
            '<w:tblW w:w="5000" w:type="pct"/>',
            "<w:tblBorders>",
            '<w:top w:val="single" w:sz="6" w:space="0" w:color="94A3B8"/>',
            '<w:left w:val="single" w:sz="6" w:space="0" w:color="94A3B8"/>',
            '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="94A3B8"/>',
            '<w:right w:val="single" w:sz="6" w:space="0" w:color="94A3B8"/>',
            '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>',
            '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>',
            "</w:tblBorders>",
            "</w:tblPr>",
            "<w:tr>",
        ]
        for h in headers:
            xml.append(
                "<w:tc>"
                '<w:tcPr><w:shd w:val="clear" w:color="auto" w:fill="1E3A8A"/></w:tcPr>'
                + self._w_p(str(h), bold=True, size_pt=10, color="FFFFFF", align="center", space_before=35, space_after=35)
                + "</w:tc>"
            )
        xml.append("</w:tr>")

        for idx, row in enumerate(rows):
            fill = "F8FAFC" if idx % 2 == 1 else "FFFFFF"
            xml.append("<w:tr>")
            for cell in row:
                xml.append(
                    "<w:tc>"
                    f'<w:tcPr><w:shd w:val="clear" w:color="auto" w:fill="{fill}"/></w:tcPr>'
                    + self._w_p(str(cell), bold=False, size_pt=9.5, color="0F172A", align="left", space_before=30, space_after=30)
                    + "</w:tc>"
                )
            xml.append("</w:tr>")

        xml.append("</w:tbl>")
        xml.append(self._w_p("", size_pt=5, space_before=15, space_after=35))
        return "".join(xml)

    def save(self, md_path: Path, docx_path: Path):
        md_path.parent.mkdir(parents=True, exist_ok=True)
        md_path.write_text("\n".join(self.md_lines) + "\n", encoding="utf-8")

        document_xml = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            "<w:body>"
            + "".join(self.docx_parts)
            + '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1134" w:right="1050" w:bottom="1134" w:left="1350"/></w:sectPr>'
            "</w:body></w:document>"
        )
        content_types_xml = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
            "</Types>"
        )
        rels_xml = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
            "</Relationships>"
        )

        docx_path.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(docx_path, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("[Content_Types].xml", content_types_xml)
            zf.writestr("_rels/.rels", rels_xml)
            zf.writestr("word/document.xml", document_xml)


def generate_unified_reports():
    if not DB_PATH.exists():
        init_database(preserve_history=True)

    boot = get_bootstrap_data()
    schema_tables = inspect_sqlite_schema()

    # Chạy số liệu thực tế từ Engine trên Hồ sơ #1 (319 Tây Sơn, Phường Kim Liên -> FPT Tower Cầu Giấy & các văn phòng)
    res_stu1 = run_dss_pipeline({"student_id": 1}, return_all_ranked=True)
    res_hcm = run_dss_pipeline({"student_id": 8}, return_all_ranked=True)
    res_dn_remote = run_dss_pipeline({"student_id": 9}, return_all_ranked=True)
    wif_stu1 = run_what_if_simulation({"student_id": 1, "added_skill_ids": [2, 15, 9]})

    # Lấy thông số tọa độ thật của Phường Kim Liên và Văn phòng FPT Tower Cầu Giấy từ DB
    conn = get_db_connection(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT * FROM wards WHERE code = 'HN_KIM_LIEN'")
    w_kim_lien = dict(cur.fetchone())
    cur.execute("SELECT * FROM offices WHERE office_code = 'OFF_FPT_CG'")
    off_fpt_cg = dict(cur.fetchone())
    cur.execute(
        "SELECT distance_km FROM ward_office_distances WHERE ward_code = 'HN_KIM_LIEN' AND office_code = 'OFF_FPT_CG'"
    )
    exact_kl_fpt_km = float(cur.fetchone()["distance_km"])
    conn.close()

    doc = UnifiedDocumentBuilder()

    doc.add_title_banner(
        org="ĐẠI HỌC BÁCH KHOA HÀ NỘI",
        subtitle="BÁO CÁO CHI TIẾT HỌC PHẦN: HỆ TRỢ GIÚP QUYẾT ĐỊNH (DECISION SUPPORT SYSTEMS)",
        title="HỆ TRỢ GIÚP QUYẾT ĐỊNH TÌM VIỆC LÀM CHO SINH VIÊN TỐT NGHIỆP (HUST CareerDSS v2.0)",
        tagline="Mô hình 4 Tiêu chí Độc lập (Kỹ năng - Lương - Khoảng cách - Hồ sơ) • Tích hợp AHP 4×4, TOPSIS, Đối chứng SAW, Địa giới Hành chính 2025 & Mô phỏng What-If",
    )

    # =========================================================================
    # CHƯƠNG 1
    # =========================================================================
    doc.add_h1("CHƯƠNG 1. GIỚI THIỆU DỰ ÁN & LUỒNG XỬ LÝ HỆ TRỢ GIÚP QUYẾT ĐỊNH")
    doc.add_h2("1.1. Đặt vấn đề và Mục tiêu Dự án")
    doc.add_p(
        "Sinh viên mới tốt nghiệp đứng trước bài toán ra quyết định bán cấu trúc (Semi-structured Decision Problem) và đa tiêu chí (MCDM): "
        "cần lựa chọn vị trí ứng tuyển tối ưu giữa hàng trăm tin tuyển dụng có yêu cầu kỹ năng, mức lương, vị trí văn phòng, hình thức làm việc (Onsite / Hybrid / Remote) "
        "và điều kiện học vấn khác nhau. Hệ thống HUST CareerDSS v2.0 được thiết kế nhằm:"
    )
    doc.add_bullets([
        "Cho phép sinh viên tự tạo mới, lưu trữ và cập nhật hồ sơ cá nhân của mình (song song với bộ hồ sơ mẫu tham khảo), chọn địa chỉ hành chính 2 cấp hiện hành của Việt Nam (mặc định Thành phố Hà Nội, hỗ trợ tra cứu từ quận/huyện và phường cũ sang xã/phường mới).",
        "Đơn giản hóa việc khai báo kỹ năng sang tích chọn nhị phân Có / Không (Checkbox) giúp giảm thao tác chủ quan và minh bạch hóa điểm độ khớp kỹ năng.",
        "Chuẩn hóa mô hình đánh giá về 4 tiêu chí cốt lõi độc lập: C1 (Kỹ năng), C2 (Lương), C3 (Khoảng cách), C4 (Hồ sơ: 0,20×Ngoại ngữ + 0,25×Kinh nghiệm + 0,15×GPA + 0,40×Ngành).",
        "Kết hợp phương pháp phân tích thứ bậc AHP 4×4 (trọng số mặc định 40% / 30% / 20% / 10%, kiểm định tỷ số nhất quán CR < 0,10) với phương pháp xếp hạng TOPSIS, đối chiếu song song với SAW và phân tích độ nhạy What-If.",
    ])

    doc.add_h2("1.2. Kiến trúc và Luồng Xử lý của Hệ thống")
    flowchart_md = """
flowchart LR
    A["1. Hồ sơ Sinh viên<br/>(Tạo mới / Hồ sơ mẫu,<br/>Địa chỉ 2 cấp 2025, Kỹ năng Có/Không)"] --> B["2. Tra cứu Khoảng cách<br/>(ward_code, office_code)<br/>Haversine × 1,25"]
    B --> C["3. Lọc Điều kiện Tuyển dụng<br/>(<= 50 km cho Onsite/Hybrid,<br/>> 50 km chỉ xét Remote,<br/>Đủ KN bắt buộc, GPA, NN, KN, Lương)"]
    D["4. Ma trận AHP 4×4<br/>(Mặc định 40/30/20/10,<br/>Kiểm tra CR < 0,10)"] --> E["5. Xếp hạng TOPSIS & SAW<br/>trên 4 Tiêu chí C1..C4"]
    C --> E
    E --> F["6. Bảng Xếp hạng, Giải thích,<br/>Lý do loại & Mô phỏng What-If<br/>(Nhãn Mới đủ điều kiện)"]
"""
    doc.add_mermaid_and_summary(
        flowchart_md,
        "Sơ đồ 1.1 — Luồng xử lý 6 bước của Hệ trợ giúp quyết định HUST CareerDSS v2.0:",
        [
            "[Bước 1: Nhập/Chọn Hồ sơ SV + Địa chỉ 2025 + Tích Kỹ năng Có/Không]",
            "   --> [Bước 2: Tính/Tra cứu khoảng cách 1 chiều Haversine * 1.25 từ Xã/Phường tới Văn phòng]",
            "   --> [Bước 3: Kiểm tra điều kiện lọc (<=50km nội đô, >50km chỉ xét Remote, kỹ năng bắt buộc, GPA, NN, KN, lương)]",
            "   --> [Bước 4: Xác định trọng số 4 tiêu chí bằng AHP 4x4 (RI=0.90, kiểm tra CR < 0.10)]",
            "   --> [Bước 5: Lượng hóa C1..C4, xếp hạng bằng TOPSIS và đối chứng thứ hạng SAW]",
            "   --> [Bước 6: Giải thích kết quả, thống kê lý do loại tin và mô phỏng What-If mở khóa việc mới đủ điều kiện]",
        ],
    )

    # =========================================================================
    # CHƯƠNG 2
    # =========================================================================
    doc.add_h1("CHƯƠNG 2. THIẾT KẾ CƠ SỞ DỮ LIỆU CHUẨN 3NF, SƠ ĐỒ ERD & TỪ ĐIỂN DỮ LIỆU")
    doc.add_h2("2.1. Cấu trúc Chuẩn hóa 3NF và Sơ đồ Quan hệ Thực thể (ERD)")
    doc.add_p(
        f"Cơ sở dữ liệu SQLite (backend/database/dss_job_matching.db) được chuẩn hóa ở dạng chuẩn 3NF gồm {len(schema_tables)} bảng. "
        "Điểm nhấn thiết kế quan trọng là tách thực thể Văn phòng (offices) khỏi Doanh nghiệp (companies) theo chuỗi quan hệ "
        "companies (1) -> offices (N) -> jobs (N), đồng thời lưu khoảng cách một chiều giả lập theo khóa ghép (ward_code, office_code) "
        "trong bảng ward_office_distances. Các quan hệ nhiều-nhiều Sinh viên - Kỹ năng (student_skills) và Việc làm - Kỹ năng (job_skills) "
        "được biểu diễn bằng bảng liên kết có khóa chính ghép chuẩn mực."
    )

    erd_mermaid = """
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
"""
    doc.add_mermaid_and_summary(
        erd_mermaid,
        "Sơ đồ 2.1 — Tóm tắt các quan hệ khóa ngoại (PK - FK) trong Lược đồ ERD 14 bảng:",
        [
            "• provinces (code PK) 1 ──< N wards (code PK, province_code FK)",
            "• wards (code PK) 1 ──< N legacy_address_aliases (id PK, ward_code FK, province_code FK)",
            "• companies (id PK) 1 ──< N offices (office_code PK, company_id FK, ward_code FK)",
            "• wards x offices ──< ward_office_distances ((ward_code, office_code) PK/FK, distance_km)",
            "• offices (office_code PK) 1 ──< N jobs (id PK, company_id FK, office_code FK, target_major_code FK NULLABLE)",
            "• jobs x skills ──< job_skills ((job_id, skill_id) PK/FK, weight, is_mandatory)",
            "• majors + provinces + wards ──< student_profiles (id PK, student_code NULLABLE, major_code FK, province_code FK, ward_code FK)",
            "• student_profiles x skills ──< student_skills ((student_id, skill_id) PK/FK)",
            "• student_profiles (id PK) 1 ──< N dss_sessions (id PK, student_id FK NULLABLE, model_version)",
        ],
    )

    doc.add_h2("2.2. Tổng quan Quy mô Dữ liệu trong 14 Bảng SQLite")
    summary_rows = [
        [idx + 1, t["table"], f"{t['row_count']} dòng", t["description"]]
        for idx, t in enumerate(schema_tables)
    ]
    doc.add_table(["STT", "Tên Bảng (SQL)", "Số Bản ghi", "Vai trò trong Hệ thống"], summary_rows)

    doc.add_h2("2.3. Từ điển Dữ liệu Chi tiết (Đối chiếu trực tiếp từ SQL Schema)")
    for idx, t in enumerate(schema_tables, start=1):
        doc.add_h3(f"Bảng 2.{idx}: {t['table']} ({t['row_count']} bản ghi) — {t['description']}")
        doc.add_table(
            ["Tên cột", "Kiểu dữ liệu", "Ràng buộc Rỗng", "Khóa (PK / FK)", "Giá trị mặc định"],
            t["columns"],
        )

    doc.add_h2("2.4. Nguồn Dữ liệu Tham chiếu và Giả định Mô phỏng Địa lý")
    doc.add_bullets([
        "Danh mục hành chính năm 2025: Áp dụng mô hình chính quyền địa phương 2 cấp (Tỉnh/Thành phố -> Xã/Phường/Đặc khu, kết thúc hoạt động cấp quận/huyện từ 01/07/2025) theo Nghị quyết 202/2025/QH15 (34 tỉnh/thành phố), Nghị quyết 1656/NQ-UBTVQH15 (126 xã/phường mới của Hà Nội) và Quyết định 19/2025/QĐ-TTg.",
        "Cơ chế tra cứu địa chỉ cũ 1–nhiều: Nhiều phường cũ khi sắp xếp lại được chia vào nhiều phường mới (ví dụ khu vực phường Ngã Tư Sở cũ thuộc quận Đống Đa cũ được phân bổ về Phường Kim Liên [khu vực 319 Tây Sơn], Phường Đống Đa và Phường Khương Đình). Bảng legacy_address_aliases cho phép tìm theo tên cũ và hiển thị các phương án mới để sinh viên xác nhận.",
        "Mã chương trình đào tạo chính thức của ĐHBK Hà Nội: Sử dụng đúng mã tuyển sinh của Trường CNTT & Truyền thông SoICT (IT1, IT2, IT-E10, IT-E6, IT-E7, IT-E15), Trường Điện - Điện tử SEEE (EE2, EE-E8, ET1) và các trường/khoa khác (ME1, EM2, MI1, CH1).",
        f"Giả định mô phỏng khoảng cách: Khoảng cách đi lại một chiều từ tâm đại diện của xã/phường w đến tọa độ văn phòng o được ước tính bằng khoảng cách đường chim bay Haversine (bán kính Trái Đất R = 6371,0 km) nhân hệ số quy đổi đường bộ 1,25. Ví dụ từ Phường Kim Liên ({w_kim_lien['rep_lat']}, {w_kim_lien['rep_lng']} — khu vực 319 Tây Sơn) đến FPT Tower Cầu Giấy ({off_fpt_cg['latitude']}, {off_fpt_cg['longitude']} — số 10 Phạm Văn Bạch) có khoảng cách tính sẵn là {exact_kl_fpt_km:.4f} km (hiển thị: {exact_kl_fpt_km:.2f} km - Ước tính).",
    ])

    # =========================================================================
    # CHƯƠNG 3
    # =========================================================================
    doc.add_h1("CHƯƠNG 3. ĐIỀU KIỆN LỌC & MÔ HÌNH TOÁN HỌC (C1–C4, AHP 4×4, TOPSIS, SAW)")
    doc.add_h2("3.1. Hệ thống Điều kiện Lọc Đầu vào (Eligibility Filtering)")
    doc.add_p(
        "Một tin tuyển dụng chỉ được đưa vào bảng xếp hạng đa tiêu chí khi thỏa mãn đồng thời các điều kiện địa lý, mong muốn của sinh viên "
        "và yêu cầu tối thiểu của nhà tuyển dụng:"
    )
    doc.add_bullets([
        "Quy tắc bán kính nội đô & ngưỡng 50 km (tính trên số thực trước khi làm tròn, áp dụng xuyên ranh giới tỉnh): Với tin Onsite và Hybrid, văn phòng phải nằm trong bán kính người dùng chọn R_user (tối đa 50,0 km và bao gồm đúng mốc 50,0 km). Với văn phòng cách xa hơn 50,0 km, chỉ các tin có hình thức Remote mới được xét tuyển (trên giao diện vẫn hiển thị rõ số km ước tính tới văn phòng).",
        "Khớp mong muốn cá nhân: Hình thức làm việc trùng với lựa chọn (hoặc 'Any'), cấp độ vị trí nằm trong tập cấp độ mong muốn, và mức lương cao nhất của tin đạt mức kỳ vọng tối thiểu (salary_max >= min_expected_salary).",
        "Đạt yêu cầu tối thiểu của nhà tuyển dụng: Sinh viên đã tích chọn đủ 100% kỹ năng bắt buộc (is_mandatory = 1) của tin, đồng thời đạt gpa >= min_gpa, english_tier >= min_english_tier và internship_months >= min_exp_months.",
        "Xử lý lý do bị loại & tập rỗng: Mọi tin không đạt đều được ghi nhận lý do loại cụ thể. Khi tập kết quả đủ điều kiện rỗng (0 tin), hệ thống giữ nguyên các điều kiện đã đặt để phản ánh trung thực thực trạng hồ sơ (người dùng có thể mô phỏng tích thêm kỹ năng ở What-If hoặc bật công tắc mở rộng tùy chọn).",
    ])

    doc.add_h2("3.2. Công thức Toán học và Hệ số của 4 Tiêu chí Đánh giá (C1 – C4)")

    doc.add_h3("a) Tiêu chí C1 — Kỹ năng (Loại BENEFIT, miền giá trị [0, 100])")
    doc.add_p(
        "Mỗi kỹ năng của sinh viên chỉ có 2 trạng thái nhị phân: x_k = 1 (đã tích Có) hoặc x_k = 0 (chưa tích). "
        "Mỗi kỹ năng k yêu cầu trong tin tuyển dụng i mang trọng số w_ik lấy từ bảng job_skills (kỹ năng bắt buộc w_ik = 2,0; kỹ năng ưu tiên w_ik = 1,0). "
        "Tin tuyển dụng không yêu cầu kỹ năng cứng đầu vào nhận mặc định C1 = 100 điểm:"
    )
    doc.add_formula(
        r"C_{1,i} = \begin{cases} 100 & \text{nếu } S_i = \emptyset \\ 100 \times \dfrac{\sum_{k \in S_i} w_{ik} \cdot x_k}{\sum_{k \in S_i} w_{ik}} & \text{nếu } S_i \neq \emptyset \end{cases}",
        "C1_i = 100 (nếu tin không yêu cầu kỹ năng), ngược lại C1_i = 100 × [Σ (w_ik · x_k)] / [Σ w_ik]",
    )

    doc.add_h3("b) Tiêu chí C2 — Lương (Loại BENEFIT, đơn vị: Triệu đồng/tháng)")
    doc.add_p("Lấy trung bình cộng dải lương công bố của tin tuyển dụng (đảm bảo tính độc lập hoàn toàn với C1 và C4):")
    doc.add_formula(
        r"C_{2,i} = \frac{\text{salary\_min}_i + \text{salary\_max}_i}{2}",
        "C2_i = (salary_min_i + salary_max_i) / 2   (triệu đồng/tháng)",
    )

    doc.add_h3("c) Tiêu chí C3 — Khoảng cách (Loại COST - Chi phí, đơn vị: km)")
    doc.add_p("Dùng khoảng cách một chiều ước tính từ xã/phường của sinh viên tới văn phòng cho việc Onsite và Hybrid; việc Remote có chi phí đi lại bằng 0 km:")
    doc.add_formula(
        r"C_{3,i} = \begin{cases} d_{w, o} = \text{Haversine}(\text{lat}_w, \text{lng}_w, \text{lat}_o, \text{lng}_o) \times 1.25 & \text{nếu work\_mode}_i \in \{\text{Onsite}, \text{Hybrid}\} \\ 0 & \text{nếu work\_mode}_i = \text{Remote} \end{cases}",
        "C3_i = Haversine × 1,25 (km) đối với Onsite/Hybrid;  C3_i = 0 (km) đối với Remote",
    )

    doc.add_h3("d) Tiêu chí C4 — Hồ sơ (Loại BENEFIT, thang điểm 10)")
    doc.add_p("Điểm Hồ sơ được tổng hợp tuyến tính từ 4 thành phần quy đổi trên thang 10 theo đúng bộ hệ số trọng số:")
    doc.add_formula(
        r"C_{4,i} = 0.20 \cdot S_{\text{NN}, i} + 0.25 \cdot S_{\text{KN}, i} + 0.15 \cdot S_{\text{GPA}, i} + 0.40 \cdot S_{\text{Ngành}, i}",
        "C4_i = 0,20 × Ngoại_ngữ + 0,25 × Kinh_nghiệm + 0,15 × GPA + 0,40 × Ngành   (thang điểm 10)",
    )
    doc.add_p("Quy tắc quy đổi từng thành phần trên thang 10 như sau:")
    doc.add_bullets([
        "Thành phần Ngành (S_Ngành, hệ số 0,40): Với việc CNTT (job_field = 'IT'), nhóm ngành CNTT HUST nhận 10 điểm, nhóm Tự động hóa/ĐTVT nhận 8 điểm, trái ngành nhận 4 điểm. Với việc Tự động hóa (job_field = 'AUTOMATION'), nhóm Tự động hóa nhận 10 điểm, nhóm CNTT HUST nhận 8 điểm, nhóm khác nhận 4 điểm. Với các việc còn lại (job_field = 'OTHER'), đúng mã ngành mục tiêu nhận 10 điểm, khác ngành nhận 4 điểm.",
        "Thành phần Kinh nghiệm (S_KN, hệ số 0,25): Khi đạt mức yêu cầu (T_stu >= T_req), S_KN = min(10; 8,0 + 0,25 × (T_stu - T_req)); nếu thấp hơn (khi bật xem mở rộng), S_KN = max(2,0; 8,0 - 1,0 × (T_req - T_stu)).",
        "Thành phần Ngoại ngữ (S_NN, hệ số 0,20): Khi đạt bậc yêu cầu (E_stu >= E_req), S_NN = min(10; 8,0 + 1,0 × (E_stu - E_req)); nếu thấp hơn, S_NN = max(2,0; 8,0 - 2,5 × (E_req - E_stu)).",
        "Thành phần GPA (S_GPA, hệ số 0,15): Khi đạt chuẩn (G_stu >= G_req), S_GPA = min(10; 8,0 + 2,5 × (G_stu - G_req)); nếu thấp hơn, S_GPA = max(2,0; 8,0 - 6,0 × (G_req - G_stu)).",
    ])

    doc.add_table(
        ["Loại việc tuyển dụng", "Nhóm ngành CNTT HUST (IT1, IT2, IT-E6/E7/E10/E15)", "Nhóm Tự động hóa / ĐTVT (EE2, EE-E8, ET1)", "Nhóm ngành khác (ME1, EM2, MI1, CH1)"],
        [
            ["Việc làm CNTT (IT)", "10,0 điểm", "8,0 điểm", "4,0 điểm"],
            ["Việc làm Tự động hóa (AUTOMATION)", "8,0 điểm", "10,0 điểm", "4,0 điểm"],
            ["Việc làm lĩnh vực khác (OTHER)", "4,0 điểm", "4,0 điểm", "10,0 điểm (nếu đúng mã ngành), 4,0 điểm (nếu khác)"],
        ],
    )

    doc.add_h2("3.3. Xác định Trọng số bằng AHP 4×4 và Xếp hạng bằng TOPSIS / SAW")
    doc.add_p(
        "Ma trận so sánh cặp AHP có kích thước 4×4 theo thứ tự [C1: Kỹ năng, C2: Lương, C3: Khoảng cách, C4: Hồ sơ]. "
        "Trọng số mặc định là 40% / 30% / 20% / 10% (ứng với ma trận nhất quán a_jk = w_j / w_k có λ_max = 4,0000 và CR = 0%). "
        "Với n = 4, chỉ số ngẫu nhiên Saaty là RI_4 = 0,90; tỷ số nhất quán được kiểm tra theo điều kiện CR = CI / 0,90 < 0,10."
    )
    doc.add_formula(
        r"r_{ij} = \frac{x_{ij}}{\sqrt{\sum_{k=1}^{m} x_{kj}^2}}, \quad v_{ij} = w_j \cdot r_{ij}, \quad D_i^+ = \sqrt{\sum_{j=1}^{4}(v_{ij} - v_j^+)^2}, \quad D_i^- = \sqrt{\sum_{j=1}^{4}(v_{ij} - v_j^-)^2}, \quad C_i^* = \frac{D_i^-}{D_i^+ + D_i^-}",
        "TOPSIS: r_ij = x_ij / sqrt(Σ x_kj²);  v_ij = w_j · r_ij;  C_i* = D_i- / (D_i+ + D_i-) ∈ [0, 1]",
    )
    doc.add_p(
        "Trong đó A+ lấy giá trị lớn nhất trên các tiêu chí lợi ích (C1, C2, C4) và giá trị nhỏ nhất trên tiêu chí chi phí (C3 - Khoảng cách); "
        "ngược lại cho A-. Song song với TOPSIS, hệ thống tính điểm SAW chuẩn hóa Min-Max để đối chứng thứ hạng. "
        "Trường hợp chỉ có 1 phương án duy nhất đủ điều kiện (D+ = D- = 0), hệ thống gán C* = 1,0 và SAW = 1,0."
    )

    # =========================================================================
    # CHƯƠNG 4
    # =========================================================================
    doc.add_h1("CHƯƠNG 4. VÍ DỤ TÍNH TOÁN THỰC TẾ CÓ THỂ CHẠY LẠI & KẾT QUẢ NGHIỆM THU")
    st1 = res_stu1["student"]
    ahp1 = res_stu1["ahp"]
    fr1 = res_stu1["filter_report"]

    doc.add_h2("4.1. Ví dụ Chạy Thực tế: Sinh viên tại 319 Tây Sơn, Phường Kim Liên (KV Ngã Tư Sở cũ)")
    doc.add_p(
        f"Xét Hồ sơ mẫu #1 trong cơ sở dữ liệu: {st1['full_name']} (MSSV: {st1['student_code']}), ngành {st1['major_code']} ({st1['major_name']}), "
        f"GPA = {st1['gpa']}/4.0, Ngoại ngữ bậc {st1['english_tier']} ({st1['english_cert']}), kinh nghiệm {st1['internship_months']} tháng, "
        f"địa chỉ cư trú tại '{st1['full_address']}', bán kính tìm việc R = {fr1['max_radius_km']} km, lương tối thiểu kỳ vọng {fr1['min_expected_salary']} triệu/tháng."
    )

    # Minh họa tính cụ thể một tin tại FPT Tower, số 10 Phạm Văn Bạch, Phường Cầu Giấy
    fpt_cg_jobs = [j for j in res_stu1["ranked_jobs"] if j["office_code"] == "OFF_FPT_CG"]
    sample_fpt_job = fpt_cg_jobs[0]
    ev_fpt = sample_fpt_job["evaluation"]
    tp_fpt = sample_fpt_job["topsis"]

    doc.add_p(
        f"Minh họa chi tiết cách tính 4 tiêu chí đối với vị trí '{sample_fpt_job['title']}' ({sample_fpt_job['job_code']}) "
        f"làm việc tại văn phòng '{sample_fpt_job['full_office_address']}' ({sample_fpt_job['work_mode']}):"
    )
    doc.add_bullets([
        f"Khoảng cách một chiều ước tính: Từ Phường Kim Liên ({w_kim_lien['rep_lat']}, {w_kim_lien['rep_lng']}) đến FPT Tower Cầu Giấy ({off_fpt_cg['latitude']}, {off_fpt_cg['longitude']}): d = Haversine × 1,25 = {exact_kl_fpt_km:.4f} km (hiển thị {ev_fpt['distance_info']['office_distance_km_display']} km - Ước tính, thỏa mãn <= 25,0 km). Vì hình thức là {sample_fpt_job['work_mode']} nên C3 = {ev_fpt['criteria_values']['C3']} km.",
        f"Điểm Kỹ năng (C1): Sinh viên đã tích khớp {ev_fpt['skill_analysis']['matched_count']}/{ev_fpt['skill_analysis']['total_required']} kỹ năng yêu cầu (tổng trọng số đạt {ev_fpt['skill_analysis']['earned_weight']}/{ev_fpt['skill_analysis']['total_weight']}) => C1 = {ev_fpt['criteria_values']['C1']} điểm.",
        f"Điểm Lương trung bình (C2): Dải lương công bố [{sample_fpt_job['salary_min']}; {sample_fpt_job['salary_max']}] triệu/tháng => C2 = ({sample_fpt_job['salary_min']} + {sample_fpt_job['salary_max']}) / 2 = {ev_fpt['criteria_values']['C2']} triệu/tháng.",
        f"Điểm Hồ sơ (C4): {ev_fpt['profile_breakdown']['formula_text']} / 10 điểm (trong đó ngành IT1 ứng tuyển việc IT đạt tối đa 10,0 điểm).",
        f"Kết quả xếp hạng trong tập {fr1['eligible_count']} việc đủ điều kiện (với trọng số AHP mặc định 40% / 30% / 20% / 10%): D+ = {tp_fpt['d_plus']:.5f}, D- = {tp_fpt['d_minus']:.5f}, C* = {tp_fpt['c_star']:.5f} (Hạng #{tp_fpt['rank']} TOPSIS, Hạng #{tp_fpt['saw_rank']} SAW).",
    ])

    doc.add_h2("4.2. Bảng Top 10 Việc làm Xếp hạng Cao nhất của Hồ sơ #1 (Trích xuất trực tiếp từ Engine)")
    top10_rows = []
    for j in res_stu1["ranked_jobs"][:10]:
        cv = j["evaluation"]["criteria_values"]
        dist_disp = j["evaluation"]["distance_info"]["office_distance_km_display"]
        tp = j["topsis"]
        top10_rows.append([
            f"#{tp['rank']}",
            j["job_code"],
            f"{j['title']} ({j['office_name']} - {j['work_mode']})",
            f"{cv['C1']}%",
            f"{cv['C2']} tr",
            f"{cv['C3']} km (VP: {dist_disp} km)",
            f"{cv['C4']}",
            f"{tp['c_star']:.4f}",
            f"#{tp['saw_rank']} ({tp['saw_score']:.4f})",
        ])
    doc.add_table(
        ["Hạng", "Mã tin", "Vị trí, Văn phòng & Hình thức", "C1 (+)", "C2 (+)", "C3 (-) / KC VP", "C4 (+)", "C* (TOPSIS)", "Hạng SAW"],
        top10_rows,
    )

    doc.add_h2("4.3. Thống kê Lý do Loại Tin và Đối chiếu Các Kịch bản Địa lý / What-If")
    rej_rows = [
        [code, label, fr1["reason_counts"].get(code, 0)]
        for code, label in fr1["reason_labels"].items()
    ]
    doc.add_table(
        ["Mã điều kiện", "Mô tả lý do không đưa vào bảng xếp hạng (Hồ sơ #1)", "Số tin vi phạm"],
        rej_rows,
    )

    doc.add_p("Tổng hợp kiểm chứng trên các kịch bản địa lý và mô phỏng độ nhạy What-If:")
    doc.add_bullets([
        f"Kịch bản Nội đô TP. Hồ Chí Minh (Hồ sơ mẫu #8 — Phường Diên Hồng, TP.HCM): Có {res_hcm['filter_report']['eligible_count']} việc làm đủ điều kiện (gồm các văn phòng tại Khu CNC Tăng Nhơn Phú, Tân Thuận, Bến Thành, Sài Gòn, Tân Bình trong bán kính 25 km và các việc Remote).",
        f"Kịch bản Xa hơn 50 km (Hồ sơ mẫu #9 — Phường Hải Châu, TP. Đà Nẵng, cách >700 km tới cả Hà Nội và TP.HCM): Có {res_dn_remote['filter_report']['eligible_count']} việc làm đủ điều kiện và 100% đều thuộc hình thức Remote (chi phí đi lại C3 = 0 km, vẫn hiển thị đầy đủ khoảng cách ước tính tới văn phòng).",
        "Kịch bản Kiểm thử Biên 49,9 / 50,0 / 50,1 km (tới FPT Tower Cầu Giấy với bán kính chọn 50,0 km): Tại Xã Lương Tài (49,90 km) và Phường Phố Hiến (đúng 50,00 km), các tin Onsite/Hybrid tại FPT Tower được chấp nhận; tại Phường Vĩnh Yên (50,10 km), các tin Onsite/Hybrid tại FPT Tower bị loại chính xác với lý do 'over_50km_not_remote'.",
        f"Kịch bản Mô phỏng What-If (Hồ sơ #1 tích bổ sung Java, Spring Boot và OOP): Số lượng việc đủ điều kiện tăng từ {wif_stu1['baseline_eligible_count']} lên {wif_stu1['simulated_eligible_count']} tin (mở khóa +{wif_stu1['newly_eligible_count']} việc làm gắn nhãn 'Mới đủ điều kiện').",
    ])

    # =========================================================================
    # CHƯƠNG 5
    # =========================================================================
    doc.add_h1("CHƯƠNG 5. HƯỚNG DẪN CHẠY LẠI DỰ ÁN & SỬ DỤNG PHẦN MỀM")
    doc.add_p("Dự án hỗ trợ chạy ở cả 2 chế độ (Máy chủ Python + SQLite hoặc Mở trực tiếp tệp HTML trên trình duyệt) và có bộ kiểm thử tự động:")
    doc.add_code_block(
        "powershell",
        """# 1. Nâng cấp / khởi tạo CSDL SQLite v2.0 và xuất dữ liệu chạy trực tiếp
python backend/database/seed_data.py
python backend/database/export_frontend_snapshot.py

# 2. Chạy bộ kiểm thử tự động (kiểm tra khóa ngoại, biên 49.9/50/50.1km & đối khớp Python == JS)
python backend/tests/test_dss_engine.py

# 3. Sinh đồng bộ Báo cáo Markdown (.md) và Microsoft Word (.docx)
python docs/generate_docx_report.py

# 4. Khởi chạy Máy chủ Web & REST API tại http://127.0.0.1:8000
python backend/main.py""",
    )

    doc.save(MD_OUT_PATH, DOCX_OUT_PATH)
    print(
        f"Generated synchronized reports:\n"
        f" - Markdown: {MD_OUT_PATH} ({MD_OUT_PATH.stat().st_size} bytes)\n"
        f" - Word DOCX: {DOCX_OUT_PATH} ({DOCX_OUT_PATH.stat().st_size} bytes)"
    )


if __name__ == "__main__":
    generate_unified_reports()
