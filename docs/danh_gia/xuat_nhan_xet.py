"""Xuất nhận xét Markdown thành HTML, Word và PDF; không sửa báo cáo gốc.

Dùng Python chuẩn + Pillow. PDF dùng Microsoft Edge headless, hồ sơ trình duyệt
tạm nằm trong workspace và được xóa sau khi đóng tiến trình.
"""
from __future__ import annotations

import html
import json
import math
import re
import shutil
import subprocess
import tempfile
import zipfile
from fractions import Fraction
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
STEM = "Nhan_xet_bao_cao_HTGQD"
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


def number(x, digits=6):
    return f"{x:.{digits}f}".replace(".", ",")


def table(headers, rows):
    return "\n".join(["| " + " | ".join(map(str, headers)) + " |",
                      "| " + " | ".join(["---"] * len(headers)) + " |"] +
                     ["| " + " | ".join(map(str, row)) + " |" for row in rows])


def build_example(e):
    ex = e["six_criteria_example"]
    c, jobs = ex["calculations"], ex["jobs"]
    headers = ["Mã", "C1", "C2", "C3", "C4", "C5", "C6"]
    skill_names = e["skill_dictionary"]
    skills = "; ".join(f"{skill_names[str(s['skill_id'])]}: {s['proficiency_level']}/5"
                       for s in ex["student_skills"])
    matrix = [[str(Fraction(v).limit_denominator(100)) for v in row] for row in ex["input_ahp_matrix"]]
    parts = ["### 5.1. Hồ sơ, dữ liệu và tập khả thi",
        "Hồ sơ số 2: ngành IT2; GPA 3,18/4; ngoại ngữ bậc 4; kinh nghiệm 5 tháng; "
        "lương mong muốn tối thiểu 12 triệu đồng/tháng; Hà Nội; tối đa 12 km theo khoảng cách "
        "hiệu dụng của bộ lọc; chấp nhận mọi hình thức làm việc. Cấu hình AHP: income_focused.",
        "Kỹ năng được dùng nguyên từ dữ liệu: " + skills + ".",
        "Ứng dụng hiện xếp hạng 118 việc cho hồ sơ này. Áp thêm điều kiện bắt buộc theo mục 3.2 "
        "còn JOB-001, JOB-003, JOB-005, JOB-006, JOB-007 và JOB-008. Cả sáu cùng nhóm "
        "Fresher Backend Engineer (Java Spring Boot), lần lượt gắn với Viettel, Techcombank, "
        "MB Bank, FPT Software, CMC và MISA trong bộ dữ liệu mô phỏng.",
        "### 5.2. Ma trận AHP và trọng số",
        "Thứ tự hàng/cột là C1, C2, C3, C4, C5, C6. Các phân số dưới đây giữ đúng giá trị đầu vào:",
        table(headers, [[f"C{i+1}", *row] for i, row in enumerate(matrix)]),
        "Thuật toán chuẩn hóa cột–trung bình hàng cho lambda ước lượng = 6,0443; CI = 0,0089; "
        "CR = 0,0071 theo cách làm tròn hiển thị của ứng dụng. Bộ trọng số trả về ở bốn chữ số "
        "thập phân có tổng 1,0001; TOPSIS chuẩn hóa lại tổng về 1. Đây là hành vi hiện tại được "
        "giữ để ví dụ tái lập được; kiến nghị lâu dài là giữ độ chính xác nội bộ.",
        table(["Loại trọng số", "C1", "C2", "C3", "C4", "C5", "C6"], [
            ["AHP hiển thị", *[number(v, 4) for v in ex["ahp"]["weights"]]],
            ["Thực dùng", *[number(v, 9) for v in c["weights"]]]]),
        "### 5.3. Ma trận quyết định X và chuẩn hóa",
        table(headers, [[job["job_code"], *[number(v, 2) for v in c["X"][i]]]
                        for i, job in enumerate(jobs)]),
        "C1 và C3 bằng nhau trên cả sáu dòng, nên không phân biệt thứ hạng trong riêng tập này. "
        "Ví dụ vẫn kiểm tra đầy đủ sáu cột, nhưng không chứng minh tác động của mọi tiêu chí trên "
        "một tập việc đa dạng. Nên bổ sung một hồ sơ khác khi đánh giá độ nhạy rộng hơn.",
        table(["Chuẩn cột", "C1", "C2", "C3", "C4", "C5", "C6"],
              [["sqrt(sum x²)", *[number(v) for v in c["column_norms"]]]]),
        "Ma trận R dưới đây được làm tròn sáu chữ số để trình bày; phép tính dùng giá trị chưa làm tròn:",
        table(headers, [[job["job_code"], *[number(v) for v in c["R"][i]]]
                        for i, job in enumerate(jobs)]),
        "### 5.4. Ma trận có trọng số và hai lý tưởng",
        table(headers, [[job["job_code"], *[number(v) for v in c["V"][i]]]
                        for i, job in enumerate(jobs)]),
        table(["Lý tưởng", "C1", "C2", "C3", "C4", "C5", "C6"],
              [["A+", *[number(v) for v in c["ideal_best"]]],
               ["A−", *[number(v) for v in c["ideal_worst"]]]]),
        "C6 là chi phí nên A+ chọn giá trị nhỏ nhất; C1–C5 là lợi ích nên A+ chọn lớn nhất.",
        "### 5.5. Kết quả TOPSIS và đối chiếu SAW",
        table(["Hạng", "Mã", "D+", "D−", "C*", "SAW"],
              [[rank+1, jobs[i]["job_code"], number(c["d_plus"][i]), number(c["d_minus"][i]),
                number(c["c_star"][i]), number(c["saw"][i])] for rank, i in enumerate(c["order"])]),
        "JOB-003 đứng đầu TOPSIS với C* = 0,691544. Ví dụ tính một dòng: "
        "0,012109890 / (0,005401498 + 0,012109890) ≈ 0,691544. "
        "Trong tập này JOB-003 có C6 tốt nhất và C4 cao nhất; JOB-006 có C2 cao nhất. "
        "SAW min–max xếp JOB-006 đầu với điểm 0,864197, còn JOB-003 có 0,813797. "
        "Khác biệt phản ánh phép chuẩn hóa và tổng hợp khác nhau; cần giải thích thay vì coi là lỗi số học.",
        "### 5.6. Kịch bản độ nhạy giữ cố định dữ liệu",
        "Giữ nguyên hồ sơ, sáu phương án và X; chỉ đổi trọng số sang cấu hình growth_focused. "
        "Kết quả TOPSIS:",
        table(["Hạng", "Mã", "C*"], [[rank+1, jobs[i]["job_code"],
              number(ex["growth_weight_scenario"]["c_star"][i])]
              for rank, i in enumerate(ex["growth_weight_scenario"]["order"])]),
        "JOB-003 giữ hạng 1; JOB-001 từ hạng 4 lên hạng 2, JOB-006 từ hạng 2 xuống hạng 4. "
        "Nhận xét phù hợp là thứ tự ưu tiên thay đổi khi phân bổ trọng số thay đổi; chưa có căn cứ "
        "suy luận xác suất được tuyển hoặc mức lương thực nhận từ các điểm này."]
    return "\n\n".join(parts)


def diagrams():
    assets = OUT / "assets"
    assets.mkdir(exist_ok=True)
    font_path = Path("C:/Windows/Fonts/arial.ttf")
    bold_path = Path("C:/Windows/Fonts/arialbd.ttf")
    font = ImageFont.truetype(str(font_path), 25)
    bold = ImageFont.truetype(str(bold_path), 29)

    def render(name, height, boxes, lines, labels):
        img = Image.new("RGB", (1500, height), "white")
        draw = ImageDraw.Draw(img)
        svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1500" height="{height}" viewBox="0 0 1500 {height}">',
               '<rect width="100%" height="100%" fill="white"/>']
        for points in lines:
            draw.line(points, fill="#475569", width=4)
            svg.append('<polyline points="' + " ".join(f"{x},{y}" for x, y in points) + '" fill="none" stroke="#475569" stroke-width="4"/>')
            end, previous = points[-1], points[-2]
            angle = math.atan2(end[1]-previous[1], end[0]-previous[0])
            triangle = [end, (end[0]-15*math.cos(angle-.45), end[1]-15*math.sin(angle-.45)),
                        (end[0]-15*math.cos(angle+.45), end[1]-15*math.sin(angle+.45))]
            draw.polygon(triangle, fill="#475569")
            svg.append('<polygon points="' + ' '.join(f'{x},{y}' for x,y in triangle) + '" fill="#475569"/>')
        for x, y, label in labels:
            bbox = draw.textbbox((x, y), label, font=font)
            draw.rectangle((bbox[0]-5, bbox[1]-3, bbox[2]+5, bbox[3]+3), fill="white")
            draw.text((x, y), label, font=font, fill="#334155")
            svg.append(f'<text x="{x}" y="{y+25}" font-family="Arial" font-size="25" fill="#334155">{html.escape(label)}</text>')
        for x, y, width, box_height, title, body in boxes:
            draw.rectangle((x, y, x+width, y+box_height), fill="#f8fafc", outline="#334155", width=3)
            draw.rectangle((x+2, y+2, x+width-2, y+47), fill="#dbeafe")
            draw.text((x+16, y+7), title, font=bold, fill="#172554")
            svg.append(f'<rect x="{x}" y="{y}" width="{width}" height="{box_height}" fill="#f8fafc" stroke="#334155" stroke-width="3"/>')
            svg.append(f'<rect x="{x+2}" y="{y+2}" width="{width-4}" height="45" fill="#dbeafe"/>')
            svg.append(f'<text x="{x+16}" y="{y+33}" font-family="Arial" font-weight="bold" font-size="29">{html.escape(title)}</text>')
            for i, text in enumerate(body):
                draw.text((x+16, y+60+i*34), text, font=font, fill="#0f172a")
                svg.append(f'<text x="{x+16}" y="{y+85+i*34}" font-family="Arial" font-size="25">{html.escape(text)}</text>')
        svg.append("</svg>")
        img.save(assets / (name + ".png"))
        (assets / (name + ".svg")).write_text("\n".join(svg), encoding="utf-8")

    render("erd", 880, [
        (50, 30, 420, 150, "MAJORS", ["PK id; code UNIQUE", "Danh mục ngành"]),
        (540, 30, 420, 150, "CRITERIA", ["PK id; code UNIQUE", "Cấu hình, chưa có liên kết FK"]),
        (1030, 30, 420, 150, "COMPANIES", ["PK id", "Tên, điểm doanh nghiệp"]),
        (50, 300, 420, 220, "STUDENT_PROFILES", ["PK id; FK major_id", "GPA, ngoại ngữ, kinh nghiệm", "Giới hạn, ưu tiên cá nhân"]),
        (540, 300, 420, 220, "DSS_SESSIONS", ["PK id; FK student_id (NULL)", "Ma trận, trọng số JSON", "CR, kết quả Top, thời điểm"]),
        (1030, 300, 420, 220, "JOBS", ["PK id; FK company_id", "FK target_major_id", "Lương, yêu cầu, điểm nền"]),
        (50, 660, 420, 190, "STUDENT_SKILLS", ["PK id; FK student_id, skill_id", "UNIQUE(student_id, skill_id)", "proficiency_level"]),
        (540, 660, 420, 190, "SKILLS", ["PK id; name UNIQUE", "Tên, nhóm kỹ năng"]),
        (1030, 660, 420, 190, "JOB_SKILLS", ["PK id; FK job_id, skill_id", "UNIQUE(job_id, skill_id)", "Mức yêu cầu; cờ bắt buộc"])],
        [[(260,180),(260,300)],[(440,180),(440,230),(1000,230),(1000,380),(1030,380)],
         [(1240,180),(1240,300)],[(260,520),(260,660)],[(470,410),(540,410)],
         [(1240,520),(1240,660)],[(540,755),(470,755)],[(960,755),(1030,755)]],
        [(274,230,"1:N"),(694,200,"1:N"),(1254,230,"1:N"),(274,578,"1:N"),
         (475,370,"1:N"),(1254,578,"1:N"),(474,718,"1:N"),(965,718,"1:N")])
    render("luong_xu_ly", 860, [
        (50,30,420,160,"HỒ SƠ SINH VIÊN",["Năng lực, giới hạn cá nhân", "Ưu tiên do người dùng đặt"]),
        (1030,30,420,160,"DỮ LIỆU VIỆC LÀM",["Thuộc tính và yêu cầu", "Nhãn dữ liệu mô phỏng"]),
        (540,240,420,170,"KIỂM TRA ĐIỀU KIỆN",["Tất cả yêu cầu bắt buộc", "Lưu nguyên nhân loại"]),
        (50,470,420,160,"AHP",["So sánh cặp, kiểm tra CR", "Chấp nhận trọng số hợp lệ"]),
        (540,470,420,160,"TOPSIS VÀ SAW",["Tập khả thi, C1–C6", "Chuẩn hóa, tính và so sánh"]),
        (1030,470,420,160,"CHƯA ĐỦ ĐIỀU KIỆN",["Không vào xếp hạng chính", "Nêu rõ điều kiện chưa đạt"]),
        (540,700,420,140,"ƯU TIÊN ỨNG TUYỂN",["Sinh viên quyết định cuối"]),
        (1030,700,420,140,"LỘ TRÌNH CẢI THIỆN",["Gợi ý kỹ năng cần bổ sung"])],
        [[(260,190),(260,220),(640,220),(640,240)],[(1240,190),(1240,220),(860,220),(860,240)],
         [(750,410),(750,470)],[(960,325),(1240,325),(1240,470)],[(470,550),(540,550)],
         [(750,630),(750,700)],[(1240,630),(1240,700)]],
        [(765,427,"Đạt"),(1040,287,"Chưa đạt")])


TOKEN = re.compile(r"(\*\*.+?\*\*|`[^`]+`|\[[^\]]+\]\([^)]+\))")


def inline(s):
    output = []
    for part in TOKEN.split(s):
        if part.startswith("**") and part.endswith("**"):
            output.append("<strong>" + html.escape(part[2:-2]) + "</strong>")
        elif part.startswith("`") and part.endswith("`"):
            output.append("<code>" + html.escape(part[1:-1]) + "</code>")
        elif re.fullmatch(r"\[[^\]]+\]\([^)]+\)", part):
            label, target = re.fullmatch(r"\[([^\]]+)\]\(([^)]+)\)", part).groups()
            output.append('<a href="' + html.escape(target, quote=True) + '">' + html.escape(label) + "</a>")
        else:
            output.append(html.escape(part))
    return "".join(output)


def plain(s):
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1 (\2)", s)
    return s.replace("**", "").replace("`", "")


def blocks(markdown):
    lines = markdown.splitlines()
    result, i = [], 0
    while i < len(lines):
        line = lines[i].strip()
        if not line or line.startswith("<!--"):
            i += 1
            continue
        if line.startswith("```"):
            body = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                body.append(lines[i]); i += 1
            result.append(("code", "\n".join(body))); i += 1
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                row = [s.strip() for s in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", cell) for cell in row):
                    rows.append(row)
                i += 1
            assert all(len(r) == len(rows[0]) for r in rows)
            result.append(("table", rows))
        elif re.match(r"^#{1,6} ", line):
            match = re.match(r"^(#+) (.+)$", line)
            result.append(("heading", (len(match[1]), match[2]))); i += 1
        elif line.startswith("!["):
            match = re.fullmatch(r"!\[([^\]]+)\]\(([^)]+)\)", line)
            result.append(("image", match.groups())); i += 1
        elif line.startswith("> "):
            result.append(("quote", line[2:])); i += 1
        elif re.match(r"^(?:\d+\.|-) ", line):
            result.append(("list", line)); i += 1
        else:
            paragraph = [line]; i += 1
            while i < len(lines) and lines[i].strip() and not re.match(r"^(?:#|\||```|!\[|>|<!--|\d+\. |- )", lines[i].strip()):
                paragraph.append(lines[i].strip()); i += 1
            result.append(("p", " ".join(paragraph)))
    return result


def write_html(content):
    toc = [(i, value[1]) for i, (kind, value) in enumerate(content) if kind == "heading" and value[0] == 2]
    body, added_toc, appendix = [], False, False
    for index, (kind, value) in enumerate(content):
        if kind == "heading":
            level, title = value
            if level == 2 and not added_toc:
                body.append('<nav><h2>Mục lục</h2>' + "".join(f'<p><a href="#s{i}">{html.escape(t)}</a></p>' for i, t in toc) + '</nav>')
                added_toc = True
            if level == 2 and title.startswith('10.'):
                body.append('<section class="appendix">')
                appendix = True
            body.append(f'<h{level} id="s{index}">{inline(title)}</h{level}>')
        elif kind == "table":
            issue_table = value[0][0] == 'Mã' and len(value[0]) == 4
            compact_table = len(value) <= 11 and sum(len(cell) for row in value for cell in row) < 1800
            classes = ' '.join(name for name, used in [('issues', issue_table), ('compact', compact_table)] if used)
            body.append('<table' + (' class="' + classes + '"' if classes else '') + '><thead><tr>' + "".join('<th>' + inline(cell) + '</th>' for cell in value[0]) + '</tr></thead><tbody>' +
                        "".join('<tr>' + "".join('<td>' + inline(cell) + '</td>' for cell in row) + '</tr>' for row in value[1:]) + '</tbody></table>')
        elif kind == "image":
            body.append('<figure><img src="' + html.escape(value[1]) + '" alt="' + html.escape(value[0]) + '"></figure>')
        elif kind == "code":
            body.append('<pre>' + html.escape(value) + '</pre>')
        elif kind == "quote":
            body.append('<blockquote>' + inline(value) + '</blockquote>')
        else:
            body.append('<p' + (' class="list"' if kind == "list" else '') + '>' + inline(value) + '</p>')
    if appendix:
        body.append('</section>')
    css = """
@page { size:A4; margin:25mm 20mm 25mm 30mm;
 @bottom-center { content:"Trang " counter(page); font-family:"Times New Roman"; font-size:10pt; color:#475569; }
 @top-right { content:"NHẬN XÉT HTGQĐ · 14/11/2026"; font-family:Arial; font-size:8pt; color:#64748b; }
}
* { box-sizing:border-box; } body { font-family:"Times New Roman",serif; font-size:13pt; line-height:1.5; color:#142033; margin:0; }
h1 { font-size:20pt; line-height:1.25; color:#172554; margin:0 0 18pt; }
h2 { font-size:15pt; color:#172554; border-bottom:1px solid #aebdd0; padding-bottom:5pt; margin:20pt 0 9pt; }
h3 { font-size:13pt; color:#1e3a5f; margin:15pt 0 6pt; }
h1,h2,h3 { break-after:avoid; } p { margin:0 0 8pt; text-align:justify; orphans:3; widows:3; }
a { color:#1d4ed8; text-decoration:none; overflow-wrap:anywhere; } code { font-family:Consolas,monospace; font-size:10pt; overflow-wrap:anywhere; }
pre { font-family:Consolas,monospace; font-size:10pt; line-height:1.45; background:#f1f5f9; border-left:3px solid #94a3b8; padding:9pt; white-space:pre-wrap; break-inside:avoid; }
table { width:100%; border-collapse:collapse; margin:9pt 0 12pt; font-size:10pt; line-height:1.3; table-layout:auto; }
.compact { break-inside:avoid; }
th,td { border:0.6pt solid #cbd5e1; padding:5pt; vertical-align:top; overflow-wrap:anywhere; }
th { background:#e8eef6; color:#172554; font-weight:bold; text-align:left; } tr { break-inside:avoid; } thead { display:table-header-group; }
tbody tr:nth-child(even) { background:#f8fafc; } blockquote { background:#f1f5f9; border-left:3px solid #3b82f6; margin:8pt 0 10pt; padding:10pt 12pt; font-style:italic; }
.issues { table-layout:fixed; } .issues th:nth-child(1) { width:8%; white-space:nowrap; } .issues td:nth-child(1) { white-space:nowrap; }
.issues th:nth-child(2) { width:22%; } .issues th:nth-child(3) { width:18%; } .issues th:nth-child(4) { width:52%; }
.appendix { break-inside:avoid; }
figure { margin:10pt 0; break-inside:avoid; } img { display:block; width:100%; height:auto; }
nav { font-size:11pt; line-height:1.4; margin:14pt 0 18pt; break-inside:avoid; } nav p { margin:2pt 0; }
.list { padding-left:10pt; } @media screen { body { max-width:210mm; margin:25px auto; padding:25mm 20mm 25mm 30mm; box-shadow:0 0 12px #ccd3df; } }
"""
    (OUT / (STEM + ".html")).write_text('<!DOCTYPE html><html lang="vi"><meta charset="utf-8"><title>Nhận xét báo cáo HTGQĐ</title><style>' + css + '</style><body>' + "\n".join(body) + '</body></html>', encoding="utf-8")


def write_docx(content):
    relationships = [("rId1", "styles", "styles.xml"), ("rId2", "footer", "footer1.xml")]
    images, image_index = [], 0

    def runs(text, size=26, bold=False, color="142033", mono=False):
        out = []
        for part in TOKEN.split(text):
            strong = bold or (part.startswith("**") and part.endswith("**"))
            code = mono or (part.startswith("`") and part.endswith("`"))
            if part.startswith("**") and part.endswith("**"): part = part[2:-2]
            if part.startswith("`") and part.endswith("`"): part = part[1:-1]
            link = re.fullmatch(r"\[([^\]]+)\]\(([^)]+)\)", part)
            target = None
            if link:
                part, target = link.groups()
            font = "Consolas" if code else "Times New Roman"
            rpr = f'<w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:cs="{font}"/><w:sz w:val="{size}"/><w:color w:val="{color}"/>'
            if strong: rpr += '<w:b/>'
            run = '<w:r><w:rPr>' + rpr + '</w:rPr><w:t xml:space="preserve">' + escape(part) + '</w:t></w:r>'
            if target:
                rid = 'rId' + str(len(relationships) + 1)
                relationships.append((rid, "hyperlink", target))
                run = f'<w:hyperlink r:id="{rid}">' + run + '</w:hyperlink>'
            out.append(run)
        return ''.join(out)

    def para(text, style=None, size=26, bold=False, keep=False, mono=False, align="both"):
        props = ''
        if style: props += f'<w:pStyle w:val="{style}"/>'
        if keep: props += '<w:keepNext/>'
        props += '<w:widowControl/>'
        if mono: props += '<w:shd w:fill="F1F5F9"/>'
        props += '<w:spacing w:after="20" w:line="260" w:lineRule="auto"/>' if mono else '<w:spacing w:after="110" w:line="360" w:lineRule="auto"/>'
        return '<w:p><w:pPr>' + props + f'<w:jc w:val="{align}"/></w:pPr>' + runs(text, size, bold, mono=mono) + '</w:p>'

    body, added_toc, appendix = [], False, False
    for block_index, (kind, value) in enumerate(content):
        if kind == "heading":
            level, title = value
            if level == 2 and title.startswith('10.'):
                appendix = True
            if level == 2 and not added_toc:
                body.append(para('Mục lục', size=30, bold=True, keep=True, align='left'))
                for block_kind, block_value in content:
                    if block_kind == 'heading' and block_value[0] == 2:
                        body.append(para(block_value[1], size=23, align='left'))
                added_toc = True
            body.append(para(title, "Title" if level == 1 else "Heading" + str(level-1),
                             size=38 if level == 1 else 30 if level == 2 else 27, bold=True, keep=True, align="left"))
        elif kind in ("p", "list", "quote"):
            body.append(para(value, "Quote" if kind == "quote" else None,
                             keep=appendix and block_index < len(content)-1))
        elif kind == "code":
            body.extend(para(line, size=21, mono=True, align="left", keep=appendix) for line in value.splitlines())
        elif kind == "table":
            n = len(value[0])
            if n == 4 and value[0][0] == "Mã": fractions = [.07,.23,.17,.53]
            elif n == 3: fractions = [.23,.34,.43]
            elif n == 4: fractions = [.14,.24,.24,.38]
            else: fractions = [1/n] * n
            widths = [int(9071*f) for f in fractions]
            xml = ['<w:tbl><w:tblPr><w:tblW w:w="9071" w:type="dxa"/>',
                   '<w:tblBorders>' + ''.join(f'<w:{s} w:val="single" w:sz="4" w:color="CBD5E1"/>' for s in ['top','left','bottom','right','insideH','insideV']) + '</w:tblBorders>',
                   '<w:tblLayout w:type="fixed"/>',
                   '<w:tblCellMar><w:top w:w="65" w:type="dxa"/><w:left w:w="75" w:type="dxa"/><w:bottom w:w="65" w:type="dxa"/><w:right w:w="75" w:type="dxa"/></w:tblCellMar></w:tblPr>',
                   '<w:tblGrid>' + ''.join(f'<w:gridCol w:w="{width}"/>' for width in widths) + '</w:tblGrid>']
            for row_index, row in enumerate(value):
                xml.append('<w:tr><w:trPr><w:cantSplit/>' + ('<w:tblHeader/>' if row_index == 0 else '') + '</w:trPr>')
                for width, cell in zip(widths, row):
                    shade = 'E8EEF6' if row_index == 0 else 'F8FAFC' if row_index % 2 == 0 else 'FFFFFF'
                    xml.append(f'<w:tc><w:tcPr><w:tcW w:w="{width}" w:type="dxa"/><w:shd w:fill="{shade}"/></w:tcPr>')
                    keep_table = len(value) <= 11 and sum(len(c) for r in value for c in r) < 1800
                    keep_xml = '<w:keepNext/>' if keep_table and row_index < len(value)-1 else ''
                    xml.append('<w:p><w:pPr>' + keep_xml + '<w:spacing w:after="30" w:line="260" w:lineRule="auto"/></w:pPr>' + runs(cell, size=21, bold=row_index == 0) + '</w:p></w:tc>')
                xml.append('</w:tr>')
            xml.append('</w:tbl>')
            body.append(''.join(xml))
            body.append(para('', size=8))
        elif kind == "image":
            image_index += 1
            path = OUT / value[1]
            with Image.open(path) as im:
                width, height = im.size
            cx = 5750000
            cy = int(cx * height / width)
            rid = 'rId' + str(len(relationships) + 1)
            relationships.append((rid, 'image', f'media/image{image_index}.png'))
            images.append((f'word/media/image{image_index}.png', path))
            body.append(f'<w:p><w:pPr><w:keepNext/></w:pPr><w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/><wp:docPr id="{image_index}" name="{escape(value[0])}"/><a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic><pic:nvPicPr><pic:cNvPr id="0" name="image{image_index}.png"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>')
    section = '<w:sectPr><w:footerReference w:type="default" r:id="rId2"/><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1417" w:right="1134" w:bottom="1417" w:left="1701" w:header="600" w:footer="600"/></w:sectPr>'
    doc = f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="{W}" xmlns:r="{REL}" xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><w:body>' + ''.join(body) + section + '</w:body></w:document>'
    styles = f'<w:styles xmlns:w="{W}"><w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/><w:sz w:val="26"/></w:rPr></w:rPrDefault></w:docDefaults>' + ''.join(f'<w:style w:type="paragraph" w:styleId="Heading{i}"><w:name w:val="heading {i}"/><w:pPr><w:keepNext/><w:spacing w:before="220" w:after="100"/><w:outlineLvl w:val="{i-1}"/></w:pPr><w:rPr><w:b/><w:color w:val="172554"/></w:rPr></w:style>' for i in [1,2]) + '</w:styles>'
    footer = f'<w:ftr xmlns:w="{W}"><w:p><w:pPr><w:jc w:val="center"/></w:pPr><w:r><w:t>Trang </w:t></w:r><w:fldSimple w:instr="PAGE"><w:r><w:t>1</w:t></w:r></w:fldSimple><w:r><w:t> / </w:t></w:r><w:fldSimple w:instr="NUMPAGES"><w:r><w:t>1</w:t></w:r></w:fldSimple></w:p></w:ftr>'
    rel_xml = '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' + ''.join(f'<Relationship Id="{rid}" Type="{REL}/{kind}" Target="{escape(target)}"' + (' TargetMode="External"' if kind == 'hyperlink' else '') + '/>' for rid, kind, target in relationships) + '</Relationships>'
    types = '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/>' + ''.join(f'<Override PartName="/word/{part}.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.{ctype}+xml"/>' for part, ctype in [('document','document.main'),('styles','styles'),('footer1','footer')]) + '</Types>'
    with zipfile.ZipFile(OUT / (STEM + '.docx'), 'w', zipfile.ZIP_DEFLATED) as archive:
        for name, data in {'[Content_Types].xml':types, '_rels/.rels':f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="{REL}/officeDocument" Target="word/document.xml"/></Relationships>', 'word/document.xml':doc, 'word/styles.xml':styles, 'word/footer1.xml':footer, 'word/_rels/document.xml.rels':rel_xml}.items():
            archive.writestr(name, data.encode('utf-8'))
        for name, path in images:
            archive.write(path, name)


def write_pdf():
    edge = Path('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe')
    if not edge.exists():
        print('PDF: Microsoft Edge chưa có; mở HTML và chọn Print > Save as PDF.')
        return
    cache = ROOT / '.cache'
    cache.mkdir(exist_ok=True)
    profile = Path(tempfile.mkdtemp(prefix='report-export-', dir=cache))
    pdf = OUT / (STEM + '.pdf')
    try:
        command = [str(edge), '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
                   '--disable-extensions', '--disable-background-networking', '--disable-component-update',
                   '--allow-file-access-from-files', '--no-pdf-header-footer', '--print-to-pdf-no-header',
                   '--user-data-dir=' + str(profile), '--print-to-pdf=' + str(pdf),
                   (OUT / (STEM + '.html')).as_uri()]
        result = subprocess.run(command, capture_output=True, timeout=55,
                                creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        if result.returncode or not pdf.exists() or pdf.stat().st_size < 10000:
            raise RuntimeError('Xuất PDF thất bại: ' + result.stderr.decode('utf-8', errors='replace')[-1200:])
        print('PDF:', pdf.name, pdf.stat().st_size, 'bytes')
    finally:
        # Chỉ xóa thư mục hồ sơ do lần chạy này tạo, sau khi kiểm tra đường dẫn tuyệt đối.
        resolved = profile.resolve()
        if resolved.parent != cache.resolve() or not resolved.name.startswith('report-export-'):
            raise RuntimeError('Unexpected browser profile path')
        shutil.rmtree(resolved, ignore_errors=True)
        if not any(cache.iterdir()):
            cache.rmdir()


def main():
    evidence = json.loads((OUT / 'bang_chung.json').read_text(encoding='utf-8'))
    path = OUT / (STEM + '.md')
    source = path.read_text(encoding='utf-8')
    replacement = '<!-- BEGIN GENERATED EXAMPLE -->\n\n' + build_example(evidence) + '\n\n<!-- END GENERATED EXAMPLE -->'
    source, count = re.subn(r'<!-- BEGIN GENERATED EXAMPLE -->.*?<!-- END GENERATED EXAMPLE -->', lambda _: replacement, source, flags=re.S)
    assert count == 1
    path.write_text(source, encoding='utf-8')
    diagrams()
    content = blocks(source)
    write_html(content)
    write_docx(content)
    print('Word/HTML:', len(content), 'blocks')
    write_pdf()


if __name__ == '__main__':
    main()
