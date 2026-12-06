# -*- coding: utf-8 -*-
"""
Danh mục Địa giới Hành chính Việt Nam năm 2025 (Mô hình chính quyền địa phương 2 cấp):
- 34 Tỉnh / Thành phố trực thuộc Trung ương (Nghị quyết 202/2025/QH15)
- Trọn bộ 126 Xã / Phường mới của Thành phố Hà Nội (51 Phường + 75 Xã theo Nghị quyết 1656/NQ-UBTVQH15)
- Các Phường / Xã / Đặc khu trọng điểm tại TP. Hồ Chí Minh và 32 tỉnh/thành còn lại
- Bảng ánh xạ tra cứu địa chỉ cũ (Quận/Huyện/Phường cũ -> nhiều Xã/Phường mới để sinh viên xác nhận)
- Công thức tính khoảng cách một chiều Haversine * 1.25 đồng nhất tuyệt đối với JavaScript
"""

from __future__ import annotations

import math
from typing import Dict, List, Tuple

EARTH_RADIUS_KM = 6371.0
ROAD_FACTOR = 1.25


def haversine_road_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """
    Tính khoảng cách đường bộ ước tính một chiều (chưa làm tròn) giữa hai tọa độ:
    d_road = Haversine(lat1, lng1, lat2, lng2) * 1.25
    """
    phi1 = math.radians(float(lat1))
    phi2 = math.radians(float(lat2))
    d_phi = math.radians(float(lat2) - float(lat1))
    d_lambda = math.radians(float(lng2) - float(lng1))

    a = (
        math.sin(d_phi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * (math.sin(d_lambda / 2.0) ** 2)
    )
    a = min(1.0, max(0.0, a))
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return EARTH_RADIUS_KM * c * ROAD_FACTOR


def lat_offset_for_exact_road_km(base_lat: float, target_road_km: float, direction: float = 1.0) -> float:
    """
    Tính vĩ độ dọc cùng kinh tuyến để Haversine * 1.25 đạt chính xác khoảng cách mong muốn (phục vụ kiểm thử mốc 49.9 / 50.0 / 50.1 km).
    """
    d_rad = target_road_km / (EARTH_RADIUS_KM * ROAD_FACTOR)
    return base_lat + direction * math.degrees(d_rad)


# Tọa độ chuẩn của Văn phòng FPT Tower (Số 10 Phạm Văn Bạch, Phường Cầu Giấy, TP. Hà Nội)
FPT_TOWER_LAT = 21.028200
FPT_TOWER_LNG = 105.788500

# 1. DANH SÁCH 34 TỈNH / THÀNH PHỐ TRỰC THUỘC TRUNG ƯƠNG (NGHỊ QUYẾT 202/2025/QH15)
PROVINCES_2025: List[Tuple[str, str, str, int, float, float, str]] = [
    # 6 Thành phố trực thuộc Trung ương
    ("HN", "Thành phố Hà Nội", "Bac", 1, 21.0285, 105.8542, "Giữ nguyên địa giới Thủ đô Hà Nội (126 xã/phường mới)"),
    ("HCM", "Thành phố Hồ Chí Minh", "Nam", 1, 10.7769, 106.7009, "Hợp nhất TP.HCM, Bình Dương và Bà Rịa - Vũng Tàu"),
    ("HP", "Thành phố Hải Phòng", "Bac", 0, 20.8449, 106.6881, "Hợp nhất TP. Hải Phòng và tỉnh Hải Dương"),
    ("DN", "Thành phố Đà Nẵng", "Trung", 0, 16.0544, 108.2022, "Hợp nhất TP. Đà Nẵng và tỉnh Quảng Nam"),
    ("CT", "Thành phố Cần Thơ", "Nam", 0, 10.0452, 105.7469, "Hợp nhất TP. Cần Thơ, Hậu Giang và Sóc Trăng"),
    ("HUE", "Thành phố Huế", "Trung", 0, 16.4637, 107.5909, "Thành phố trực thuộc Trung ương giữ nguyên"),
    # 28 Tỉnh
    ("BN", "Tỉnh Bắc Ninh", "Bac", 0, 21.1861, 106.0763, "Hợp nhất tỉnh Bắc Ninh và tỉnh Bắc Giang"),
    ("HY", "Tỉnh Hưng Yên", "Bac", 0, 20.6464, 106.0511, "Hợp nhất tỉnh Hưng Yên và tỉnh Thái Bình"),
    ("NB", "Tỉnh Ninh Bình", "Bac", 0, 20.2506, 105.9745, "Hợp nhất tỉnh Ninh Bình, Nam Định và Hà Nam"),
    ("PT", "Tỉnh Phú Thọ", "Bac", 0, 21.3227, 105.4019, "Hợp nhất tỉnh Phú Thọ, Vĩnh Phúc và Hòa Bình"),
    ("TN", "Tỉnh Thái Nguyên", "Bac", 0, 21.5942, 105.8482, "Hợp nhất tỉnh Thái Nguyên và tỉnh Bắc Kạn"),
    ("QN", "Tỉnh Quảng Ninh", "Bac", 0, 20.9599, 107.0425, "Giữ nguyên tỉnh Quảng Ninh"),
    ("TQ", "Tỉnh Tuyên Quang", "Bac", 0, 21.8236, 105.2142, "Hợp nhất tỉnh Tuyên Quang và tỉnh Hà Giang"),
    ("LC", "Tỉnh Lào Cai", "Bac", 0, 22.4856, 103.9707, "Hợp nhất tỉnh Lào Cai và tỉnh Yên Bái"),
    ("CB", "Tỉnh Cao Bằng", "Bac", 0, 22.6663, 106.2522, "Giữ nguyên tỉnh Cao Bằng"),
    ("LS", "Tỉnh Lạng Sơn", "Bac", 0, 21.8537, 106.7615, "Giữ nguyên tỉnh Lạng Sơn"),
    ("LCH", "Tỉnh Lai Châu", "Bac", 0, 22.3862, 103.4703, "Giữ nguyên tỉnh Lai Châu"),
    ("DB", "Tỉnh Điện Biên", "Bac", 0, 21.3860, 103.0169, "Giữ nguyên tỉnh Điện Biên"),
    ("SL", "Tỉnh Sơn La", "Bac", 0, 21.3256, 103.9188, "Giữ nguyên tỉnh Sơn La"),
    ("TH", "Tỉnh Thanh Hóa", "Trung", 0, 19.8067, 105.7852, "Giữ nguyên tỉnh Thanh Hóa"),
    ("NA", "Tỉnh Nghệ An", "Trung", 0, 18.6796, 105.6813, "Giữ nguyên tỉnh Nghệ An"),
    ("HT", "Tỉnh Hà Tĩnh", "Trung", 0, 18.3428, 105.9057, "Giữ nguyên tỉnh Hà Tĩnh"),
    ("QT", "Tỉnh Quảng Trị", "Trung", 0, 16.8163, 107.1003, "Hợp nhất tỉnh Quảng Trị và tỉnh Quảng Bình"),
    ("QNG", "Tỉnh Quảng Ngãi", "Trung", 0, 15.1214, 108.8044, "Hợp nhất tỉnh Quảng Ngãi và tỉnh Kon Tum"),
    ("GL", "Tỉnh Gia Lai", "Trung", 0, 13.9833, 108.0000, "Hợp nhất tỉnh Gia Lai và tỉnh Bình Định"),
    ("KH", "Tỉnh Khánh Hòa", "Trung", 0, 12.2388, 109.1967, "Hợp nhất tỉnh Khánh Hòa và tỉnh Ninh Thuận"),
    ("LD", "Tỉnh Lâm Đồng", "Nam", 0, 11.9404, 108.4583, "Hợp nhất tỉnh Lâm Đồng, Đắk Nông và Bình Thuận"),
    ("DL", "Tỉnh Đắk Lắk", "Trung", 0, 12.6667, 108.0500, "Hợp nhất tỉnh Đắk Lắk và tỉnh Phú Yên"),
    ("DNA", "Tỉnh Đồng Nai", "Nam", 0, 10.9574, 106.8427, "Hợp nhất tỉnh Đồng Nai và tỉnh Bình Phước"),
    ("TNI", "Tỉnh Tây Ninh", "Nam", 0, 11.3100, 106.0983, "Hợp nhất tỉnh Tây Ninh và tỉnh Long An"),
    ("DT", "Tỉnh Đồng Tháp", "Nam", 0, 10.4593, 105.6324, "Hợp nhất tỉnh Đồng Tháp và tỉnh Tiền Giang"),
    ("VL", "Tỉnh Vĩnh Long", "Nam", 0, 10.2537, 105.9722, "Hợp nhất tỉnh Vĩnh Long, Bến Tre và Trà Vinh"),
    ("AG", "Tỉnh An Giang", "Nam", 0, 10.3864, 105.4352, "Hợp nhất tỉnh An Giang và tỉnh Kiên Giang"),
    ("CM", "Tỉnh Cà Mau", "Nam", 0, 9.1769, 105.1524, "Hợp nhất tỉnh Cà Mau và tỉnh Bạc Liêu"),
]


# 2. TRỌN BỘ 126 ĐƠN VỊ CẤP XÃ CỦA THÀNH PHỐ HÀ NỘI (51 PHƯỜNG + 75 XÃ)
HANOI_51_WARDS: List[Tuple[str, str, str, str, int, float, float, str]] = [
    # Khu vực Hoàn Kiếm - Ba Đình
    ("HN_HOAN_KIEM", "HN", "Phường Hoàn Kiếm", "Phường", 1, 21.0288, 105.8525, "KV Hồ Gươm, Hàng Bạc, Hàng Đào, Lý Thái Tổ, Tràng Tiền"),
    ("HN_CUA_NAM", "HN", "Phường Cửa Nam", "Phường", 1, 21.0218, 105.8505, "KV Trần Hưng Đạo, Phan Chu Trinh, Hàng Bài, Quang Trung"),
    ("HN_BA_DINH", "HN", "Phường Ba Đình", "Phường", 1, 21.0355, 105.8360, "KV Quán Thánh, Trúc Bạch, Điện Biên, Đội Cấn"),
    ("HN_NGOC_HA", "HN", "Phường Ngọc Hà", "Phường", 1, 21.0372, 105.8188, "KV Vĩnh Phúc, Liễu Giai, Cống Vị, Đội Cấn"),
    ("HN_GIANG_VO", "HN", "Phường Giảng Võ", "Phường", 1, 21.0268, 105.8165, "KV Kim Mã, Ngọc Khánh, Giảng Võ, Thành Công"),
    ("HN_HONG_HA", "HN", "Phường Hồng Hà", "Phường", 1, 21.0450, 105.8530, "KV Phúc Xá, Chương Dương, Phúc Tân, Tứ Liên ven sông Hồng"),

    # Khu vực Đống Đa - Kim Liên - Ngã Tư Sở
    ("HN_KIM_LIEN", "HN", "Phường Kim Liên", "Phường", 1, 21.0048, 105.8285, "KV 319 Tây Sơn (Ngã Tư Sở cũ), Kim Liên, Khương Thượng, Phương Mai"),
    ("HN_DONG_DA", "HN", "Phường Đống Đa", "Phường", 1, 21.0118, 105.8202, "KV Thịnh Quang, Thái Hà, Hoàng Cầu, Láng Hạ, một phần Ngã Tư Sở"),
    ("HN_VAN_MIEU", "HN", "Phường Văn Miếu - Quốc Tử Giám", "Phường", 1, 21.0245, 105.8355, "KV Khâm Thiên, Văn Chương, Hàng Bột, Văn Miếu"),
    ("HN_LANG", "HN", "Phường Láng", "Phường", 1, 21.0215, 105.8058, "KV Láng Thượng, Chùa Láng, Nguyễn Chí Thanh, Huỳnh Thúc Kháng"),
    ("HN_O_CHO_DUA", "HN", "Phường Ô Chợ Dừa", "Phường", 1, 21.0192, 105.8275, "KV Ô Chợ Dừa, Cát Linh, Hào Nam, Xã Đàn"),

    # Khu vực Hai Bà Trưng - Bách Khoa
    ("HN_BACH_MAI", "HN", "Phường Bạch Mai", "Phường", 1, 21.0031, 105.8462, "KV ĐHBK Hà Nội (Bách Khoa), Bạch Mai, Đồng Tâm, Tạ Quang Bửu"),
    ("HN_HAI_BA_TRUNG", "HN", "Phường Hai Bà Trưng", "Phường", 1, 21.0135, 105.8515, "KV Phố Huế, Lê Đại Hành, Nguyễn Du, Bà Triệu"),
    ("HN_VINH_TUY", "HN", "Phường Vĩnh Tuy", "Phường", 1, 20.9958, 105.8682, "KV Times City Minh Khai, Thanh Lương, Mai Động"),

    # Khu vực Thanh Xuân - Ngã Tư Sở phía Nam
    ("HN_THANH_XUAN", "HN", "Phường Thanh Xuân", "Phường", 1, 20.9968, 105.8038, "KV Khuất Duy Tiến, Thanh Xuân Trung, Nhân Chính, Nguyễn Tuân"),
    ("HN_KHUONG_DINH", "HN", "Phường Khương Đình", "Phường", 1, 20.9935, 105.8148, "KV Thượng Đình (gần Ngã Tư Sở), Khương Trung, Hạ Đình"),
    ("HN_PHUONG_LIET", "HN", "Phường Phương Liệt", "Phường", 1, 20.9912, 105.8365, "KV Trường Chinh, Giải Phóng, Khương Mai, Định Công"),

    # Khu vực Cầu Giấy - Yên Hòa - Nghĩa Đô
    ("HN_CAU_GIAY", "HN", "Phường Cầu Giấy", "Phường", 1, 21.0285, 105.7888, "KV Duy Tân, Phạm Văn Bạch (FPT Tower), Dịch Vọng, Dịch Vọng Hậu"),
    ("HN_YEN_HOA", "HN", "Phường Yên Hòa", "Phường", 1, 21.0135, 105.7965, "KV Trung Hòa, Trần Duy Hưng, Trung Kính, Mễ Trì"),
    ("HN_NGHIA_DO", "HN", "Phường Nghĩa Đô", "Phường", 1, 21.0442, 105.7952, "KV Nghĩa Tân, Hoàng Quốc Việt, Mai Dịch, Quan Hoa"),

    # Khu vực Tây Hồ
    ("HN_TAY_HO", "HN", "Phường Tây Hồ", "Phường", 1, 21.0620, 105.8185, "KV Quảng An, Nhật Tân, Xuân La, Lạc Long Quân"),
    ("HN_PHU_THUONG", "HN", "Phường Phú Thượng", "Phường", 1, 21.0845, 105.8090, "KV Ciputra, Phú Thượng, Nhật Tân phía Bắc"),

    # Khu vực Nam Từ Liêm & Bắc Từ Liêm
    ("HN_TU_LIEM", "HN", "Phường Từ Liêm", "Phường", 1, 21.0172, 105.7785, "KV Mỹ Đình, Phạm Hùng (Keangnam), Cầu Diễn"),
    ("HN_XUAN_PHUONG", "HN", "Phường Xuân Phương", "Phường", 1, 21.0335, 105.7445, "KV Xuân Phương, Phương Canh, Nhổn"),
    ("HN_TAY_MO", "HN", "Phường Tây Mỗ", "Phường", 1, 21.0045, 105.7465, "KV Vinhomes Smart City, Tây Mỗ"),
    ("HN_DAI_MO", "HN", "Phường Đại Mỗ", "Phường", 1, 20.9895, 105.7645, "KV Đại Mỗ, Tố Hữu, Trung Văn"),
    ("HN_XUAN_DINH", "HN", "Phường Xuân Đỉnh", "Phường", 1, 21.0645, 105.7925, "KV Ngoại Giao Đoàn, Tây Hồ Tây (Samsung R&D), Xuân Tảo"),
    ("HN_DONG_NGAC", "HN", "Phường Đông Ngạc", "Phường", 1, 21.0785, 105.7795, "KV Học viện Tài chính, Cổ Nhuế 2, Đức Thắng"),
    ("HN_THUONG_CAT", "HN", "Phường Thượng Cát", "Phường", 1, 21.0825, 105.7435, "KV Thượng Cát, Liên Mạc, Tây Tựu"),
    ("HN_PHU_DIEN", "HN", "Phường Phú Diễn", "Phường", 1, 21.0465, 105.7655, "KV Phú Diễn, Phúc Diễn, Cổ Nhuế 1"),
    ("HN_TAY_TUU", "HN", "Phường Tây Tựu", "Phường", 1, 21.0625, 105.7365, "KV Tây Tựu, Minh Khai Bắc Từ Liêm"),

    # Khu vực Hoàng Mai
    ("HN_HOANG_MAI", "HN", "Phường Hoàng Mai", "Phường", 1, 20.9745, 105.8475, "KV Giáp Bát, Thịnh Liệt, Tân Mai, Hoàng Văn Thụ"),
    ("HN_VINH_HUNG", "HN", "Phường Vĩnh Hưng", "Phường", 1, 20.9845, 105.8755, "KV Vĩnh Hưng, Lĩnh Nam, Thanh Trì Hoàng Mai"),
    ("HN_TUONG_MAI", "HN", "Phường Tương Mai", "Phường", 1, 20.9885, 105.8495, "KV Tương Mai, Trương Định, Tân Mai"),
    ("HN_DINH_CONG", "HN", "Phường Định Công", "Phường", 1, 20.9785, 105.8285, "KV Định Công, Đại Kim, Linh Đàm phía Bắc"),
    ("HN_HOANG_LIET", "HN", "Phường Hoàng Liệt", "Phường", 1, 20.9645, 105.8325, "KV Bán đảo Linh Đàm, Pháp Vân, Giải Phóng"),
    ("HN_YEN_SO", "HN", "Phường Yên Sở", "Phường", 1, 20.9625, 105.8625, "KV Công viên Yên Sở, Gamuda, Trần Phú"),
    ("HN_LINH_NAM", "HN", "Phường Lĩnh Nam", "Phường", 1, 20.9725, 105.8885, "KV Lĩnh Nam, Thúy Lĩnh, Trần Phú ven sông"),

    # Khu vực Long Biên
    ("HN_LONG_BIEN", "HN", "Phường Long Biên", "Phường", 1, 21.0265, 105.8985, "KV Long Biên, Thạch Bàn, Cổ Linh (Aeon Mall)"),
    ("HN_BO_DE", "HN", "Phường Bồ Đề", "Phường", 1, 21.0425, 105.8765, "KV Bồ Đề, Ngọc Lâm, Gia Thụy, Nguyễn Văn Cừ"),
    ("HN_VIET_HUNG", "HN", "Phường Việt Hưng", "Phường", 1, 21.0585, 105.9045, "KV Khu ĐTM Việt Hưng, Đức Giang, Thượng Thanh"),
    ("HN_PHUC_LOI", "HN", "Phường Phúc Lợi", "Phường", 1, 21.0415, 105.9265, "KV Vinhomes Riverside (VinBigdata), Sài Đồng, Phúc Đồng"),

    # Khu vực Hà Đông
    ("HN_HA_DONG", "HN", "Phường Hà Đông", "Phường", 1, 20.9715, 105.7785, "KV Quang Trung, Nguyễn Trãi, Yết Kiêu, Văn Quán"),
    ("HN_DUONG_NOI", "HN", "Phường Dương Nội", "Phường", 1, 20.9815, 105.7485, "KV Dương Nội, Aeon Mall Hà Đông, La Khê"),
    ("HN_YEN_NGHIA", "HN", "Phường Yên Nghĩa", "Phường", 1, 20.9515, 105.7365, "KV Bến xe Yên Nghĩa, Đồng Mai"),
    ("HN_PHU_LUONG", "HN", "Phường Phú Lương", "Phường", 1, 20.9445, 105.7625, "KV Phú Lương, Phú Lãm, Ba La"),
    ("HN_KIEN_HUNG", "HN", "Phường Kiến Hưng", "Phường", 1, 20.9545, 105.7915, "KV Kiến Hưng, Khu đô thị Xa La, Hà Cầu"),
    ("HN_MO_LAO", "HN", "Phường Mộ Lao", "Phường", 1, 20.9825, 105.7865, "KV Làng Việt kiều Châu Âu, Mộ Lao, Văn Quán, Học viện BCVT"),

    # Khu vực Sơn Tây
    ("HN_SON_TAY", "HN", "Phường Sơn Tây", "Phường", 0, 21.1385, 105.5045, "KV Thành cổ Sơn Tây, Lê Lợi, Quang Trung, Ngô Quyền"),
    ("HN_TUNG_THIEN", "HN", "Phường Tùng Thiện", "Phường", 0, 21.1085, 105.4895, "KV Trung Sơn Trầm, Tùng Thiện, Xuân Khanh"),
    ("HN_DOAI_PHUONG", "HN", "Phường Đoài Phương", "Phường", 0, 21.1485, 105.4655, "KV Sơn Đông, Cổ Đông phía Bắc Sơn Tây"),
]

HANOI_75_COMMUNES: List[Tuple[str, str, str, str, int, float, float, str]] = [
    # Đô thị vệ tinh Hòa Lạc - Thạch Thất - Quốc Oai
    ("HN_HOA_LAC", "HN", "Xã Hòa Lạc", "Xã", 0, 21.0025, 105.5265, "Khu Công nghệ cao Hòa Lạc, ĐHQG Hà Nội, FPT Hòa Lạc"),
    ("HN_THACH_THAT", "HN", "Xã Thạch Thất", "Xã", 0, 21.0465, 105.5815, "KV Liên Quan, Đại Đồng, Cẩm Yên"),
    ("HN_TAY_PHUONG", "HN", "Xã Tây Phương", "Xã", 0, 21.0285, 105.5965, "KV Chùa Tây Phương, Thạch Xá, Phùng Xá"),
    ("HN_HA_BANG", "HN", "Xã Hạ Bằng", "Xã", 0, 21.0165, 105.5625, "KV Hạ Bằng, Tân Xã giáp Khu CNC Hòa Lạc"),
    ("HN_YEN_XUAN", "HN", "Xã Yên Xuân", "Xã", 0, 20.9685, 105.4985, "KV Yên Bình, Yên Trung, Tiến Xuân"),
    ("HN_QUOC_OAI", "HN", "Xã Quốc Oai", "Xã", 0, 20.9915, 105.6415, "KV Thị trấn Quốc Oai, Sài Sơn, Thạch Thán"),
    ("HN_KIEU_PHU", "HN", "Xã Kiều Phú", "Xã", 0, 20.9685, 105.6125, "KV Tuyết Nghĩa, Liệp Tuyết, Cấn Hữu"),
    ("HN_PHU_CAT", "HN", "Xã Phú Cát", "Xã", 0, 20.9765, 105.5525, "KV Phú Cát, Khu công nghiệp Phú Cát Hòa Lạc"),
    ("HN_HUNG_DAO", "HN", "Xã Hưng Đạo", "Xã", 0, 20.9655, 105.6625, "KV Hưng Đạo, Cộng Hòa, Đồng Quang"),

    # Khu vực Đông Anh (5 xã)
    ("HN_DONG_ANH", "HN", "Xã Đông Anh", "Xã", 0, 21.1385, 105.8485, "KV Trung tâm Đông Anh, Cổ Loa, Uy Nỗ, Đông Hội"),
    ("HN_THU_LAM", "HN", "Xã Thư Lâm", "Xã", 0, 21.1785, 105.8825, "KV Thụy Lâm, Vân Hà, Xuân Nộn"),
    ("HN_PHUC_THINH", "HN", "Xã Phúc Thịnh", "Xã", 0, 21.1645, 105.8165, "KV Nguyên Khê, Bắc Hồng, Nam Hồng"),
    ("HN_THIEN_LOC", "HN", "Xã Thiên Lộc", "Xã", 0, 21.1245, 105.7765, "KV KCN Bắc Thăng Long (Canon, Panasonic), Kim Chung, Hải Bối"),
    ("HN_VINH_THANH", "HN", "Xã Vĩnh Thanh", "Xã", 0, 21.1065, 105.8225, "KV Vĩnh Ngọc, Tàm Xá, Hải Bối chân cầu Nhật Tân"),

    # Khu vực Gia Lâm (4 xã)
    ("HN_GIA_LAM", "HN", "Xã Gia Lâm", "Xã", 0, 21.0125, 105.9465, "KV Trâu Quỳ (Học viện Nông nghiệp), Vinhomes Ocean Park, Dương Xá"),
    ("HN_BAT_TRANG", "HN", "Xã Bát Tràng", "Xã", 0, 20.9785, 105.9185, "KV Làng gốm Bát Tràng, Đa Tốn, Cự Khối"),
    ("HN_THUAN_AN", "HN", "Xã Thuận An", "Xã", 0, 21.0325, 105.9825, "KV Đặng Xá, Dương Quang, Lệ Chi"),
    ("HN_PHU_DONG", "HN", "Xã Phù Đổng", "Xã", 0, 21.0685, 105.9465, "KV Yên Viên, Ninh Hiệp, Phù Đổng"),

    # Khu vực Sóc Sơn (5 xã)
    ("HN_SOC_SON", "HN", "Xã Sóc Sơn", "Xã", 0, 21.2585, 105.8485, "KV Thị trấn Sóc Sơn, Phù Linh, Tiên Dược"),
    ("HN_NOI_BAI", "HN", "Xã Nội Bài", "Xã", 0, 21.2185, 105.7985, "KV Sân bay Quốc tế Nội Bài, Phú Minh, Mai Đình"),
    ("HN_KIM_ANH", "HN", "Xã Kim Anh", "Xã", 0, 21.2485, 105.7525, "KV Minh Phú, Minh Trí, Tân Dân"),
    ("HN_TRUNG_GIA", "HN", "Xã Trung Giã", "Xã", 0, 21.3185, 105.8625, "KV Trung Giã, Bắc Sơn, Nam Sơn"),
    ("HN_DA_PHUC", "HN", "Xã Đa Phúc", "Xã", 0, 21.2685, 105.9185, "KV Xuân Giang, Đức Hòa, Tân Hưng"),

    # Khu vực Thanh Trì (5 xã)
    ("HN_THANH_TRI", "HN", "Xã Thanh Trì", "Xã", 0, 20.9425, 105.8465, "KV Văn Điển, Tứ Hiệp, Ngũ Hiệp"),
    ("HN_DAI_THANH", "HN", "Xã Đại Thanh", "Xã", 0, 20.9545, 105.8085, "KV Cầu Bươu, Tả Thanh Oai, Tân Triều"),
    ("HN_NGOC_HOI", "HN", "Xã Ngọc Hồi", "Xã", 0, 20.9185, 105.8485, "KV Ga Ngọc Hồi, Liên Ninh, Vĩnh Quỳnh"),
    ("HN_NAM_PHU", "HN", "Xã Nam Phù", "Xã", 0, 20.9165, 105.8865, "KV Đông Mỹ, Duyên Hà, Vạn Phúc Thanh Trì"),
    ("HN_YEN_MY_HN", "HN", "Xã Yên Mỹ", "Xã", 0, 20.9385, 105.8825, "KV Yên Mỹ, Tứ Hiệp ven sông Hồng"),

    # Khu vực Hoài Đức (4 xã)
    ("HN_HOAI_DUC", "HN", "Xã Hoài Đức", "Xã", 0, 21.0645, 105.7045, "KV Trạm Trôi, Kim Chung - Di Trạch"),
    ("HN_AN_KHANH", "HN", "Xã An Khánh", "Xã", 0, 21.0025, 105.7165, "KV Splendora Bắc An Khánh, Thiên đường Bảo Sơn"),
    ("HN_DUONG_HOA", "HN", "Xã Dương Hòa", "Xã", 0, 21.0385, 105.6785, "KV Dương Liễu, Minh Khai, Cát Quế"),
    ("HN_SON_DONG", "HN", "Xã Sơn Đồng", "Xã", 0, 21.0365, 105.7065, "KV Sơn Đồng, Vân Canh, Lại Yên"),

    # Khu vực Đan Phượng (3 xã)
    ("HN_DAN_PHUONG", "HN", "Xã Đan Phượng", "Xã", 0, 21.0885, 105.6685, "KV Thị trấn Phùng, Tân Hội, Đan Phượng"),
    ("HN_LIEN_MINH", "HN", "Xã Liên Minh", "Xã", 0, 21.1165, 105.6525, "KV Trung Châu, Thọ An, Thọ Xuân"),
    ("HN_O_DIEN", "HN", "Xã Ô Diên", "Xã", 0, 21.0985, 105.7025, "KV Hạ Mỗ, Hồng Hà, Tân Lập"),

    # Khu vực Mê Linh (4 xã)
    ("HN_ME_LINH", "HN", "Xã Mê Linh", "Xã", 0, 21.1785, 105.7245, "KV Đại Thịnh, Mê Linh, Tiền Phong"),
    ("HN_QUANG_MINH", "HN", "Xã Quang Minh", "Xã", 0, 21.1925, 105.7685, "KV KCN Quang Minh, Chi Đông"),
    ("HN_YEN_LANG", "HN", "Xã Yên Lãng", "Xã", 0, 21.1865, 105.6745, "KV Liên Mạc, Thạch Đà, Chu Phan"),
    ("HN_TIEN_THANG", "HN", "Xã Tiến Thắng", "Xã", 0, 21.2165, 105.7045, "KV Tiến Thắng, Tự Lập, Tam Đồng"),

    # Khu vực Phúc Thọ (3 xã)
    ("HN_PHUC_THO", "HN", "Xã Phúc Thọ", "Xã", 0, 21.1065, 105.5765, "KV Thị trấn Phúc Thọ, Trạch Mỹ Lộc"),
    ("HN_PHUC_LOC", "HN", "Xã Phúc Lộc", "Xã", 0, 21.1365, 105.5885, "KV Võng Xuyên, Xuân Đình, Sen Phương"),
    ("HN_HAT_MON", "HN", "Xã Hát Môn", "Xã", 0, 21.1125, 105.6225, "KV Hát Môn, Tam Hiệp, Ngọc Tảo"),

    # Khu vực Ba Vì (8 xã)
    ("HN_QUANG_OAI", "HN", "Xã Quảng Oai", "Xã", 0, 21.1985, 105.4325, "KV Thị trấn Tây Đằng, Chu Minh, Tiên Phong"),
    ("HN_VAT_LAI", "HN", "Xã Vật Lại", "Xã", 0, 21.1825, 105.3885, "KV Vật Lại, Đồng Thái, Phú Sơn"),
    ("HN_CO_DO", "HN", "Xã Cổ Đô", "Xã", 0, 21.2465, 105.3785, "KV Cổ Đô, Phong Vân, Phú Cường"),
    ("HN_BAT_BAT", "HN", "Xã Bất Bạt", "Xã", 0, 21.1685, 105.3325, "KV Sơn Đà, Tòng Bạt, Cẩm Lĩnh"),
    ("HN_SUOI_HAI", "HN", "Xã Suối Hai", "Xã", 0, 21.1185, 105.4125, "KV Tản Lĩnh, Ba Trại, Hồ Suối Hai"),
    ("HN_BA_VI", "HN", "Xã Ba Vì", "Xã", 0, 21.0685, 105.3625, "KV Vườn Quốc gia Ba Vì, Vân Hòa, Yên Bài"),
    ("HN_YEN_BAI", "HN", "Xã Yên Bài", "Xã", 0, 21.0385, 105.4245, "KV Yên Bài, Minh Quang"),
    ("HN_MINH_CHAU", "HN", "Xã Minh Châu", "Xã", 0, 21.1885, 105.4785, "Xã đảo Minh Châu"),

    # Khu vực Chương Mỹ (6 xã)
    ("HN_CHUONG_MY", "HN", "Xã Chương Mỹ", "Xã", 0, 20.9185, 105.7045, "KV Chúc Sơn, Ngọc Hòa, Phụng Châu"),
    ("HN_PHU_NGHIA", "HN", "Xã Phú Nghĩa", "Xã", 0, 20.9025, 105.6545, "KV KCN Phú Nghĩa, Trường Yên"),
    ("HN_XUAN_MAI", "HN", "Xã Xuân Mai", "Xã", 0, 20.8925, 105.5785, "KV Thị trấn Xuân Mai, Thủy Xuân Tiên"),
    ("HN_TRAN_PHU_CM", "HN", "Xã Trần Phú", "Xã", 0, 20.8385, 105.6225, "KV Trần Phú, Mỹ Lương, Hoàng Văn Thụ"),
    ("HN_HOA_PHU", "HN", "Xã Hòa Phú", "Xã", 0, 20.8525, 105.6885, "KV Hòa Chính, Phú Nam An"),
    ("HN_QUANG_BI", "HN", "Xã Quảng Bị", "Xã", 0, 20.8765, 105.7025, "KV Quảng Bị, Tốt Động, Hợp Đồng"),

    # Khu vực Thanh Oai (4 xã)
    ("HN_THANH_OAI", "HN", "Xã Thanh Oai", "Xã", 0, 20.8645, 105.7685, "KV Thị trấn Kim Bài, Thanh Mai"),
    ("HN_BINH_MINH", "HN", "Xã Bình Minh", "Xã", 0, 20.9085, 105.7785, "KV Bích Hòa, Cự Khê (KĐT Thanh Hà), Mỹ Hưng"),
    ("HN_TAM_HUNG", "HN", "Xã Tam Hưng", "Xã", 0, 20.8845, 105.7985, "KV Tam Hưng, Thanh Thùy, Thanh Văn"),
    ("HN_DAN_HOA", "HN", "Xã Dân Hòa", "Xã", 0, 20.8365, 105.7785, "KV Dân Hòa, Tân Ước, Liên Châu"),

    # Khu vực Thường Tín (4 xã)
    ("HN_THUONG_TIN", "HN", "Xã Thường Tín", "Xã", 0, 20.8715, 105.8585, "KV Thị trấn Thường Tín, Văn Bình, Nhị Khê"),
    ("HN_THUONG_PHUC", "HN", "Xã Thượng Phúc", "Xã", 0, 20.8245, 105.8685, "KV Tân Minh, Nguyễn Trãi, Quất Động"),
    ("HN_CHUONG_DUONG", "HN", "Xã Chương Dương", "Xã", 0, 20.8185, 105.9045, "KV Chương Dương, Tự Nhiên, Lê Lợi"),
    ("HN_HONG_VAN", "HN", "Xã Hồng Vân", "Xã", 0, 20.8885, 105.8945, "KV Hồng Vân, Ninh Sở, Duyên Thái"),

    # Khu vực Phú Xuyên (4 xã)
    ("HN_PHU_XUYEN", "HN", "Xã Phú Xuyên", "Xã", 0, 20.7385, 105.9125, "KV Thị trấn Phú Xuyên, Nam Phong"),
    ("HN_PHUONG_DUC", "HN", "Xã Phượng Dực", "Xã", 0, 20.7525, 105.8625, "KV Phượng Dực, Phú Túc"),
    ("HN_CHUYEN_MY", "HN", "Xã Chuyên Mỹ", "Xã", 0, 20.7125, 105.8825, "KV Chuyên Mỹ, Tân Dân"),
    ("HN_DAI_XUYEN", "HN", "Xã Đại Xuyên", "Xã", 0, 20.7085, 105.9285, "KV Đại Xuyên, Phú Minh, Cầu Giẽ"),

    # Khu vực Ứng Hòa (4 xã)
    ("HN_VAN_DINH", "HN", "Xã Vân Đình", "Xã", 0, 20.7325, 105.7725, "KV Thị trấn Vân Đình, Liên Bạt, Phương Tú"),
    ("HN_UNG_THIEN", "HN", "Xã Ứng Thiên", "Xã", 0, 20.7785, 105.7885, "KV Quảng Phú Cầu, Viên An"),
    ("HN_HOA_XA", "HN", "Xã Hòa Xá", "Xã", 0, 20.6985, 105.7525, "KV Hòa Xá, Hòa Nam, Đại Hùng"),
    ("HN_UNG_HOA", "HN", "Xã Ứng Hòa", "Xã", 0, 20.7145, 105.8185, "KV Trầm Lộng, Đại Cường, Kim Đường"),

    # Khu vực Mỹ Đức (3 xã)
    ("HN_MY_DUC", "HN", "Xã Mỹ Đức", "Xã", 0, 20.6885, 105.7245, "KV Thị trấn Đại Nghĩa, Hợp Thanh, An Mỹ"),
    ("HN_HONG_SON", "HN", "Xã Hồng Sơn", "Xã", 0, 20.7425, 105.6985, "KV Hồng Sơn, Lê Thanh, Xuy Xá"),
    ("HN_HUONG_SON", "HN", "Xã Hương Sơn", "Xã", 0, 20.6185, 105.7485, "KV Chùa Hương, Hương Sơn, Hùng Tiến"),
]


# 3. CÁC PHƯỜNG / XÃ / ĐẶC KHU TẠI TP. HỒ CHÍ MINH VÀ 32 TỈNH / THÀNH CÒN LẠI
# (Bao gồm 3 đơn vị cấp xã giáp ranh ở Bắc Ninh / Hưng Yên / Phú Thọ có khoảng cách chính xác 49.9 / 50.0 / 50.1 km tới FPT Tower Cầu Giấy để kiểm thử biên)
HCM_AND_PROVINCE_WARDS: List[Tuple[str, str, str, str, int, float, float, str]] = [
    # --- TP. Hồ Chí Minh (24 đơn vị trọng điểm) ---
    ("HCM_SAI_GON", "HCM", "Phường Sài Gòn", "Phường", 1, 10.7798, 106.7015, "KV Đồng Khởi, Nguyễn Huệ, Lê Lợi (Quận 1 cũ)"),
    ("HCM_BEN_THANH", "HCM", "Phường Bến Thành", "Phường", 1, 10.7721, 106.6958, "KV Chợ Bến Thành, Saigon Centre, Phạm Ngũ Lão (Quận 1 cũ)"),
    ("HCM_TAN_DINH", "HCM", "Phường Tân Định", "Phường", 1, 10.7892, 106.6915, "KV Hai Bà Trưng, Đa Kao, Tân Định (Quận 1 cũ)"),
    ("HCM_CAU_ONG_LANH", "HCM", "Phường Cầu Ông Lãnh", "Phường", 1, 10.7645, 106.6925, "KV Nguyễn Thái Học, Cô Giang (Quận 1 cũ)"),
    ("HCM_XUAN_HOA", "HCM", "Phường Xuân Hòa", "Phường", 1, 10.7835, 106.6865, "KV Võ Thị Sáu, Nam Kỳ Khởi Nghĩa (Quận 3 cũ)"),
    ("HCM_BAN_CO", "HCM", "Phường Bàn Cờ", "Phường", 1, 10.7715, 106.6785, "KV Nguyễn Đình Chiểu, Điện Biên Phủ (Quận 3 cũ)"),
    ("HCM_TAN_THUAN", "HCM", "Phường Tân Thuận", "Phường", 1, 10.7545, 106.7365, "KV Khu chế xuất Tân Thuận, VNG Campus (Quận 7 cũ)"),
    ("HCM_TAN_MY", "HCM", "Phường Tân Mỹ", "Phường", 1, 10.7295, 106.7215, "KV Khu đô thị Phú Mỹ Hưng, Tân Phú (Quận 7 cũ)"),
    ("HCM_TANG_NHON_PHU", "HCM", "Phường Tăng Nhơn Phú", "Phường", 1, 10.8455, 106.7945, "KV Khu Công nghệ cao TP.HCM - SHTP, FPT F-Town (TP. Thủ Đức cũ)"),
    ("HCM_THU_DUC", "HCM", "Phường Thủ Đức", "Phường", 1, 10.8515, 106.7585, "KV Võ Văn Ngân, Bình Thọ (TP. Thủ Đức cũ)"),
    ("HCM_LINH_XUAN", "HCM", "Phường Linh Xuân", "Phường", 1, 10.8745, 106.7985, "KV Làng Đại học Quốc gia TP.HCM, Linh Trung (TP. Thủ Đức cũ)"),
    ("HCM_AN_KHANH", "HCM", "Phường An Khánh", "Phường", 1, 10.7845, 106.7265, "KV Khu đô thị mới Thủ Thiêm, Sala, Thảo Điền"),
    ("HCM_TAN_BINH", "HCM", "Phường Tân Bình", "Phường", 1, 10.8015, 106.6425, "KV Cộng Hòa, Tòa nhà E.Town, Hoàng Hoa Thám (Q. Tân Bình cũ)"),
    ("HCM_TAN_SON_HOA", "HCM", "Phường Tân Sơn Hòa", "Phường", 1, 10.8115, 106.6655, "KV Sân bay Tân Sơn Nhất, Trường Sơn, Phổ Quang"),
    ("HCM_GIA_DINH", "HCM", "Phường Gia Định", "Phường", 1, 10.8045, 106.6955, "KV Phan Đăng Lưu, Bạch Đằng (Q. Bình Thạnh cũ)"),
    ("HCM_THANH_MY_TAY", "HCM", "Phường Thạnh Mỹ Tây", "Phường", 1, 10.7945, 106.7185, "KV Vinhomes Central Park, Landmark 81, Điện Biên Phủ"),
    ("HCM_PHU_NHUAN", "HCM", "Phường Phú Nhuận", "Phường", 1, 10.7985, 106.6785, "KV Nguyễn Văn Trỗi, Phan Xích Long (Q. Phú Nhuận cũ)"),
    ("HCM_GO_VAP", "HCM", "Phường Gò Vấp", "Phường", 1, 10.8345, 106.6685, "KV Quang Trung, CityLand Park Hills (Q. Gò Vấp cũ)"),
    ("HCM_DIEN_HONG", "HCM", "Phường Diên Hồng", "Phường", 1, 10.7725, 106.6655, "KV Đại học Bách Khoa TP.HCM - Lý Thường Kiệt (Quận 10 cũ)"),
    ("HCM_CHO_LON", "HCM", "Phường Chợ Lớn", "Phường", 1, 10.7545, 106.6625, "KV Nguyễn Trãi, Hồng Bàng (Quận 5 cũ)"),
    ("HCM_DI_AN", "HCM", "Phường Dĩ An", "Phường", 0, 10.8925, 106.7685, "KV Dĩ An, giáp Khu ĐHQG TP.HCM (Bình Dương cũ)"),
    ("HCM_THU_DAU_MOT", "HCM", "Phường Thủ Dầu Một", "Phường", 0, 10.9805, 106.6515, "KV Trung tâm Bình Dương cũ, VSIP"),
    ("HCM_VUNG_TAU", "HCM", "Phường Vũng Tàu", "Phường", 0, 10.3460, 107.0843, "KV TP. Vũng Tàu cũ"),
    ("HCM_CON_DAO", "HCM", "Đặc khu Côn Đảo", "Đặc khu", 0, 8.6833, 106.6000, "Đặc khu hải đảo Côn Đảo"),

    # --- Các đơn vị giáp ranh Hà Nội (Có hiệu chuẩn chính xác mốc 49.9 / 50.0 / 50.1 km tới FPT Tower Cầu Giấy) ---
    ("BN_TU_SON", "BN", "Phường Từ Sơn", "Phường", 1, 21.1185, 105.9565, "KV Từ Sơn, KCN VSIP Bắc Ninh (~18km từ Hà Nội)"),
    ("BN_KINH_BAC", "BN", "Phường Kinh Bắc", "Phường", 1, 21.1861, 106.0763, "KV Trung tâm TP. Bắc Ninh cũ (~34km từ Hà Nội)"),
    ("BN_YEN_PHONG", "BN", "Xã Yên Phong", "Xã", 0, 21.2045, 105.9625, "KV KCN Yên Phong Samsung Bắc Ninh"),
    ("BN_LUONG_TAI_499", "BN", "Xã Lương Tài", "Xã", 0, lat_offset_for_exact_road_km(FPT_TOWER_LAT, 49.9, 1.0), FPT_TOWER_LNG, "Khu vực giáp ranh mốc kiểm thử 49,9 km tới FPT Tower Cầu Giấy"),
    ("HY_VAN_GIANG", "HY", "Xã Văn Giang", "Xã", 0, 20.9525, 105.9325, "KV Khu đô thị Ecopark, Văn Giang (~16km từ trung tâm Hà Nội)"),
    ("HY_MY_HAO", "HY", "Phường Mỹ Hào", "Phường", 0, 20.9325, 106.0585, "KV Phố Nối, Mỹ Hào (~30km từ Hà Nội)"),
    ("HY_PHO_HIEN", "HY", "Phường Phố Hiến", "Phường", 1, 20.66847135763251, FPT_TOWER_LNG, "Khu vực mốc kiểm thử đúng 50,0 km tới FPT Tower Cầu Giấy"),
    ("PT_PHUC_YEN", "PT", "Phường Phúc Yên", "Phường", 0, 21.2365, 105.7085, "KV Phúc Yên, Vĩnh Phúc cũ (~26km từ Hà Nội)"),
    ("PT_VINH_YEN", "PT", "Phường Vĩnh Yên", "Phường", 1, lat_offset_for_exact_road_km(FPT_TOWER_LAT, 50.1, 1.0), FPT_TOWER_LNG, "Khu vực mốc kiểm thử 50,1 km tới FPT Tower Cầu Giấy"),
    ("PT_VIET_TRI", "PT", "Phường Việt Trì", "Phường", 1, 21.3227, 105.4019, "KV Trung tâm Việt Trì, Phú Thọ"),
    ("PT_HOA_BINH", "PT", "Phường Hòa Bình", "Phường", 1, 20.8172, 105.3376, "KV TP. Hòa Bình cũ"),

    # --- Các tỉnh/thành còn lại trên toàn quốc (Đảm bảo đủ 34/34 Tỉnh/TP đều có Phường/Xã lựa chọn) ---
    ("HP_HONG_BANG", "HP", "Phường Hồng Bàng", "Phường", 1, 20.8585, 106.6785, "KV Trung tâm TP. Hải Phòng"),
    ("HP_HAI_DUONG", "HP", "Phường Hải Dương", "Phường", 1, 20.9373, 106.3146, "KV Trung tâm TP. Hải Dương cũ"),
    ("HP_CAT_HAI", "HP", "Đặc khu Cát Hải", "Đặc khu", 0, 20.7265, 107.0485, "Đặc khu đảo Cát Bà - Cát Hải"),
    ("DN_HAI_CHAU", "DN", "Phường Hải Châu", "Phường", 1, 16.0678, 108.2208, "KV Trung tâm TP. Đà Nẵng, Công viên Phần mềm"),
    ("DN_NGU_HANH_SON", "DN", "Phường Ngũ Hành Sơn", "Phường", 1, 15.9785, 108.2615, "KV Khu đô thị FPT City Đà Nẵng"),
    ("DN_TAM_KY", "DN", "Phường Tam Kỳ", "Phường", 1, 15.5736, 108.4740, "KV Tam Kỳ, Quảng Nam cũ"),
    ("CT_NINH_KIEU", "CT", "Phường Ninh Kiều", "Phường", 1, 10.0342, 105.7875, "KV Bến Ninh Kiều, Trung tâm TP. Cần Thơ"),
    ("HUE_THUAN_HOA", "HUE", "Phường Thuận Hóa", "Phường", 1, 16.4637, 107.5909, "KV Trung tâm Nam sông Hương, TP. Huế"),
    ("NB_HOA_LU", "NB", "Phường Hoa Lư", "Phường", 1, 20.2506, 105.9745, "KV Trung tâm tỉnh Ninh Bình"),
    ("NB_NAM_DINH", "NB", "Phường Nam Định", "Phường", 1, 20.4388, 106.1621, "KV TP. Nam Định cũ"),
    ("NB_PHU_LY", "NB", "Phường Phủ Lý", "Phường", 1, 20.5411, 105.9139, "KV Phủ Lý, Hà Nam cũ"),
    ("TN_PHAN_DINH_PHUNG", "TN", "Phường Phan Đình Phùng", "Phường", 1, 21.5942, 105.8482, "KV Trung tâm Thái Nguyên"),
    ("QN_HA_LONG", "QN", "Phường Hạ Long", "Phường", 1, 20.9599, 107.0425, "KV Hòn Gai, Bãi Cháy, Quảng Ninh"),
    ("TQ_MINH_XUAN", "TQ", "Phường Minh Xuân", "Phường", 1, 21.8236, 105.2142, "KV Trung tâm Tuyên Quang"),
    ("LC_LAO_CAI", "LC", "Phường Lào Cai", "Phường", 1, 22.4856, 103.9707, "KV Trung tâm Lào Cai"),
    ("CB_THUC_PHAN", "CB", "Phường Thục Phán", "Phường", 1, 22.6663, 106.2522, "KV Trung tâm Cao Bằng"),
    ("LS_DONG_KINH", "LS", "Phường Đông Kinh", "Phường", 1, 21.8537, 106.7615, "KV Trung tâm Lạng Sơn"),
    ("LCH_TAN_PHONG", "LCH", "Phường Tân Phong", "Phường", 1, 22.3862, 103.4703, "KV Trung tâm Lai Châu"),
    ("DB_MUONG_THANH", "DB", "Phường Mường Thanh", "Phường", 1, 21.3860, 103.0169, "KV Trung tâm Điện Biên Phủ"),
    ("SL_TO_HIEU", "SL", "Phường Tô Hiệu", "Phường", 1, 21.3256, 103.9188, "KV Trung tâm Sơn La"),
    ("TH_HAC_THANH", "TH", "Phường Hạc Thành", "Phường", 1, 19.8067, 105.7852, "KV Trung tâm Thanh Hóa"),
    ("NA_TRUONG_VINH", "NA", "Phường Trường Vinh", "Phường", 1, 18.6796, 105.6813, "KV TP. Vinh cũ, Nghệ An"),
    ("HT_THANH_SEN", "HT", "Phường Thành Sen", "Phường", 1, 18.3428, 105.9057, "KV Trung tâm Hà Tĩnh"),
    ("QT_DONG_HOI", "QT", "Phường Đồng Hới", "Phường", 1, 17.4689, 106.6223, "KV Trung tâm Đồng Hới, Quảng Trị mới"),
    ("QNG_CAM_THANH", "QNG", "Phường Cẩm Thành", "Phường", 1, 15.1214, 108.8044, "KV Trung tâm Quảng Ngãi"),
    ("GL_QUY_NHON", "GL", "Phường Quy Nhơn", "Phường", 1, 13.7820, 109.2197, "KV Trung tâm Quy Nhơn - Thung lũng AI Quy Hòa, Gia Lai mới"),
    ("KH_NHA_TRANG", "KH", "Phường Nha Trang", "Phường", 1, 12.2388, 109.1967, "KV Trung tâm Nha Trang, Khánh Hòa"),
    ("LD_XUAN_HUONG", "LD", "Phường Xuân Hương - Đà Lạt", "Phường", 1, 11.9404, 108.4583, "KV Trung tâm Đà Lạt, Lâm Đồng"),
    ("DL_BUON_MA_THUOT", "DL", "Phường Buôn Ma Thuột", "Phường", 1, 12.6667, 108.0500, "KV Trung tâm Buôn Ma Thuột, Đắk Lắk"),
    ("DNA_BIEN_HOA", "DNA", "Phường Trấn Biên", "Phường", 1, 10.9574, 106.8427, "KV Trung tâm Biên Hòa, Đồng Nai"),
    ("TNI_LONG_AN", "TNI", "Phường Long An", "Phường", 1, 10.5359, 106.4137, "KV Tân An, Tây Ninh mới"),
    ("DT_MY_THO", "DT", "Phường Mỹ Tho", "Phường", 1, 10.3600, 106.3600, "KV Mỹ Tho, Đồng Tháp mới"),
    ("VL_LONG_CHAU", "VL", "Phường Long Châu", "Phường", 1, 10.2537, 105.9722, "KV Trung tâm Vĩnh Long"),
    ("AG_RACH_GIA", "AG", "Phường Rạch Giá", "Phường", 1, 10.0125, 105.0809, "KV Rạch Giá, An Giang mới"),
    ("AG_PHU_QUOC", "AG", "Đặc khu Phú Quốc", "Đặc khu", 0, 10.2270, 103.9632, "Đặc khu đảo Phú Quốc"),
    ("CM_TAN_THANH", "CM", "Phường Tân Thành", "Phường", 1, 9.1769, 105.1524, "KV Trung tâm Cà Mau"),
]

ALL_WARDS_2025 = HANOI_51_WARDS + HANOI_75_COMMUNES + HCM_AND_PROVINCE_WARDS


# 4. TỪ ĐIỂN ÁNH XẠ ĐỊA CHỈ CŨ -> ĐỊA CHỈ MỚI (HỖ TRỢ QUAN HỆ 1 TÊN CŨ -> NHIỀU PHƯỜNG MỚI ĐỂ SINH VIÊN XÁC NHẬN)
LEGACY_ADDRESS_ALIASES: List[Tuple[str, str, str, str]] = [
    # Ngã Tư Sở cũ (chia vào Phường Kim Liên, Phường Đống Đa, Phường Khương Đình)
    ("Phường Ngã Tư Sở (Q. Đống Đa cũ)", "HN", "HN_KIM_LIEN", "Dãy số lẻ đường Tây Sơn (VD: 319 Tây Sơn), khu vực giáp Khương Thượng"),
    ("Phường Ngã Tư Sở (Q. Đống Đa cũ)", "HN", "HN_DONG_DA", "Dãy đường Láng, Thái Thịnh, Vĩnh Hồ, phía Bắc cầu vượt Ngã Tư Sở"),
    ("Phường Ngã Tư Sở (Q. Đống Đa cũ)", "HN", "HN_KHUONG_DINH", "Phía Nam đường Nguyễn Trãi - Trường Chinh giáp Thượng Đình, Khương Trung"),

    # Khu vực Quận Đống Đa cũ
    ("Quận Đống Đa (cũ)", "HN", "HN_KIM_LIEN", "Gồm Kim Liên, Khương Thượng, Phương Mai, khu vực 319 Tây Sơn"),
    ("Quận Đống Đa (cũ)", "HN", "HN_DONG_DA", "Gồm Thịnh Quang, Thái Hà, Hoàng Cầu, Quang Trung"),
    ("Quận Đống Đa (cũ)", "HN", "HN_LANG", "Gồm Láng Thượng, Láng Hạ, Chùa Láng"),
    ("Quận Đống Đa (cũ)", "HN", "HN_O_CHO_DUA", "Gồm Ô Chợ Dừa, Cát Linh, Hào Nam, Xã Đàn"),
    ("Quận Đống Đa (cũ)", "HN", "HN_VAN_MIEU", "Gồm Khâm Thiên, Văn Chương, Văn Miếu - Quốc Tử Giám"),

    # Khu vực Bách Khoa - Quận Hai Bà Trưng cũ
    ("Phường Bách Khoa / Đồng Tâm (Q. Hai Bà Trưng cũ)", "HN", "HN_BACH_MAI", "Khu vực Đại học Bách Khoa Hà Nội, Tạ Quang Bửu, Trần Đại Nghĩa, Bạch Mai"),
    ("Quận Hai Bà Trưng (cũ)", "HN", "HN_BACH_MAI", "Gồm Bách Khoa, Bạch Mai, Đồng Tâm, Quỳnh Mai, một phần Minh Khai"),
    ("Quận Hai Bà Trưng (cũ)", "HN", "HN_HAI_BA_TRUNG", "Gồm Phố Huế, Lê Đại Hành, Nguyễn Du, Phạm Đình Hổ"),
    ("Quận Hai Bà Trưng (cũ)", "HN", "HN_VINH_TUY", "Gồm Vĩnh Tuy, Times City Minh Khai, Thanh Lương"),

    # Khu vực Quận Cầu Giấy cũ
    ("Quận Cầu Giấy / Phường Dịch Vọng Hậu (cũ)", "HN", "HN_CAU_GIAY", "Khu vực Duy Tân, Phạm Văn Bạch (FPT Tower), Dịch Vọng, Quan Hoa"),
    ("Quận Cầu Giấy / Phường Trung Hòa (cũ)", "HN", "HN_YEN_HOA", "Khu vực Trần Duy Hưng, Trung Kính, Yên Hòa"),
    ("Quận Cầu Giấy / Phường Nghĩa Tân (cũ)", "HN", "HN_NGHIA_DO", "Khu vực Hoàng Quốc Việt, Nghĩa Tân, Mai Dịch"),

    # Khu vực Quận Thanh Xuân cũ
    ("Quận Thanh Xuân (cũ)", "HN", "HN_THANH_XUAN", "Khu vực Thanh Xuân Trung, Nhân Chính, Khuất Duy Tiến"),
    ("Quận Thanh Xuân (cũ)", "HN", "HN_KHUONG_DINH", "Khu vực Thượng Đình, Khương Trung, Hạ Đình"),
    ("Quận Thanh Xuân (cũ)", "HN", "HN_PHUONG_LIET", "Khu vực Phương Liệt, Khương Mai, Trường Chinh"),

    # Khu vực Nam/Bắc Từ Liêm & Hòa Lạc
    ("Quận Nam Từ Liêm / Mỹ Đình (cũ)", "HN", "HN_TU_LIEM", "Khu vực Mỹ Đình 1-2, Phạm Hùng, Keangnam, Cầu Diễn"),
    ("Quận Nam Từ Liêm / Mỹ Đình (cũ)", "HN", "HN_TAY_MO", "Khu vực Vinhomes Smart City, Tây Mỗ"),
    ("Huyện Thạch Thất / Hòa Lạc (cũ)", "HN", "HN_HOA_LAC", "Khu Công nghệ cao Hòa Lạc, Thạch Hòa, Tân Xã"),

    # Khu vực Quận 1 & TP. Thủ Đức (TP.HCM cũ)
    ("Quận 1 (TP.HCM cũ)", "HCM", "HCM_SAI_GON", "Khu vực Nguyễn Huệ, Đồng Khởi, Bến Nghé cũ"),
    ("Quận 1 (TP.HCM cũ)", "HCM", "HCM_BEN_THANH", "Khu vực Chợ Bến Thành, Lê Lai, Phạm Ngũ Lão"),
    ("Quận 1 (TP.HCM cũ)", "HCM", "HCM_TAN_DINH", "Khu vực Tân Định, Đa Kao"),
    ("TP. Thủ Đức / Quận 9 (TP.HCM cũ)", "HCM", "HCM_TANG_NHON_PHU", "Khu Công nghệ cao TP.HCM (SHTP), Hiệp Phú, Tăng Nhơn Phú"),
    ("TP. Thủ Đức / Quận 9 (TP.HCM cũ)", "HCM", "HCM_LINH_XUAN", "Khu vực Đại học Quốc gia TP.HCM, Linh Trung, Linh Xuân"),
    ("TP. Thủ Đức / Quận 9 (TP.HCM cũ)", "HCM", "HCM_AN_KHANH", "Khu đô thị Thủ Thiêm, Thảo Điền, An Phú"),
    ("Tỉnh Bình Dương (cũ - nay thuộc TP.HCM)", "HCM", "HCM_DI_AN", "TP. Dĩ An cũ, giáp Làng ĐHQG"),
    ("Tỉnh Bình Dương (cũ - nay thuộc TP.HCM)", "HCM", "HCM_THU_DAU_MOT", "TP. Thủ Dầu Một cũ, VSIP 1"),
]
