# NHẬN XÉT BÁO CÁO HỆ TRỢ GIÚP QUYẾT ĐỊNH

**Đề tài:** Trợ giúp sinh viên tốt nghiệp tìm việc làm

**Ngày đánh giá:** 14/11/2026. **Phạm vi:** bản PDF 17 trang, ứng dụng Python/JavaScript và cơ sở dữ liệu hiện có. Số trang trong tài liệu này là số trang vật lý của PDF, kể cả trang trắng đầu tiên.

**Sản phẩm:** nhận xét có bằng chứng và đề xuất chỉnh sửa. Các ví dụ tính toán mới dưới đây là tài liệu hỗ trợ sửa báo cáo; kết quả theo quy tắc lọc được kiến nghị được ghi nhãn riêng với kết quả ứng dụng hiện hành.

## 1. Kết luận đánh giá

**Báo cáo có nền tảng tốt về cách đặt bài toán và lời văn, nhưng cần sửa đáng kể tính thống nhất giữa mô hình được mô tả và ứng dụng.** Vấn đề lớn nhất không nằm ở phép tính Bảng 2: bảng này đúng theo quy tắc lấy nghịch đảo khoảng cách mà PDF sử dụng. Vấn đề là ứng dụng sử dụng hệ tiêu chí, quy tắc lượng hóa và cơ chế sàng lọc khác.

Những điểm nên giữ: xác định sinh viên là chủ thể quyết định; xem vị trí tuyển dụng là phương án; giải thích được sự xung đột giữa thu nhập, năng lực và điều kiện làm việc; phân biệt ràng buộc cứng với ưu tiên; công bố dữ liệu mô phỏng; diễn giải chỉ số TOPSIS theo tập phương án tương đối. Bố cục từ phân tích bài toán đến dữ liệu, phương pháp và kết luận là phù hợp cho báo cáo giữa kỳ.

Những điểm cần sửa trước khi nộp: mô hình 4 tiêu chí chưa khớp ứng dụng 6 tiêu chí; ràng buộc bắt buộc chưa được thực thi đầy đủ; ví dụ minh họa chưa truy xuất từ dữ liệu ứng dụng; sơ đồ cơ sở dữ liệu khác lược đồ SQL; một số công thức và hệ số thiếu giải thích; PDF có lỗi trang trắng, ký hiệu toán và ngắt bảng.

Chưa có rubric chính thức nên không quy đổi thành điểm số. Nhận xét chia thành ba loại: **lỗi đã xác nhận** bằng tính lại, chạy chương trình hoặc quan sát PDF; **hạn chế mô hình** cần nêu trung thực; **đề xuất nâng chất lượng** giúp báo cáo dễ kiểm chứng và dễ bảo vệ.

## 2. Danh mục vấn đề theo mức ưu tiên

| Mã | Mức độ / loại | Vị trí PDF | Nội dung cần sửa |
| --- | --- | --- | --- |
| F01 | Rất cao / không thống nhất | Trang 6–7, 12–14; mục 2.3, 4.4–4.5 | Chuyển mô tả 4 tiêu chí sang C1–C6; trình bày AHP đang sử dụng thay vì chỉ nêu như khả năng mở rộng. |
| F02 | Rất cao / lỗi chức năng | Trang 7–8; mục 2.4 | Thực thi điều kiện bắt buộc trước xếp hạng; mức kỹ năng thấp hơn yêu cầu cũng phải bị phát hiện. |
| F03 | Rất cao / không thống nhất | Trang 11–13; mục 4.3–4.4 | Đồng bộ cách xử lý tiêu chí chi phí và tính lại ví dụ. Phép nghịch đảo trong PDF không tương đương cách ứng dụng chọn min/max. |
| F04 | Rất cao / lỗi chức năng | Đối chiếu mục 2.4, 4.2 với ứng dụng | Cơ chế tự nới lỏng đang đưa việc không đạt điều kiện vào bảng xếp hạng chính. |
| F05 | Cao / lỗi chức năng | Mục 4.5; chức năng AHP | Trọng số âm được chấp nhận; đầu vào sai độ dài hoặc toàn 0 bị thay bằng trọng số khác mà không báo rõ; CR cao vẫn được dùng để xếp hạng. |
| F06 | Cao / lỗi chức năng | Trang 4, 13, 16; phân tích độ nhạy | What-If dùng danh sách gốc đã cắt 30 việc, dẫn đến điểm gốc giả bằng 0 và mức cải thiện sai. |
| F07 | Cao / không thống nhất | Trang 9–10; mục 3, Hình 2 | ERD, tên bảng, kiểu khóa và một số thuộc tính chưa khớp cơ sở dữ liệu thực tế. |
| F08 | Cao / không thống nhất | Trang 14–16; mục 5 | 18 việc, 6 doanh nghiệp, 3 hồ sơ trong PDF khác dữ liệu ứng dụng: 153 việc, 25 doanh nghiệp, 10 hồ sơ. |
| F09 | Cao / hạn chế mô hình | Mục 2.3, 4 và 5 | Các hệ số lượng hóa, nội suy lương, ma trận tương thích ngành và điểm định tính chưa được hiệu chuẩn bằng dữ liệu thực. |
| F10 | Vừa / thiếu đặc tả | Trang 5–6; mục 2.1–2.2 | Hàm mục tiêu quá tổng quát; cần nối các biến với phép tính cụ thể và làm rõ vai trò trọng số, ngưỡng, lựa chọn cuối cùng. |
| F11 | Vừa / lỗi trường hợp biên | Đối chiếu mục 4.2 với ứng dụng | TOPSIS xử lý được tập rỗng, nhưng What-If trên tập rỗng gây KeyError 'weights'. |
| F12 | Vừa / sai khác triển khai | Hai chế độ Python/JavaScript | Thứ tự Top 30 giống nhau trên 10 hồ sơ kiểm tra, nhưng có điểm thành phần lệch 0,01; không nên khẳng định đồng bộ 100% giá trị. |
| F13 | Vừa / lỗi trình bày | Trang 1–2, 5–6, 12–13; toàn tài liệu | Trang trắng đầu; bìa thiếu thông tin; ký hiệu thành ô vuông; Bảng 1 bị ngắt; thiếu mục lục và số trang; đang dùng Letter. |
| F14 | Vừa / thiếu chứng cứ học thuật | Trang 17 và phần lý thuyết | Thiếu trích dẫn trong nội dung và tài liệu gốc AHP/TOPSIS; cần kiểm tra ấn bản sách Turban thực sự sử dụng. |

Thứ tự sửa đề nghị: chốt đặc tả F01–F06, cập nhật dữ liệu và ERD F07–F09, viết lại ví dụ và các đoạn kết luận, cuối cùng chuẩn hóa trình bày và kiểm tra bản xuất.

## 3. Kiểm tra thuật toán và các bằng chứng

### 3.1. Ví dụ TOPSIS trong PDF: đúng số học, khác biến thể

Tính lại độc lập từ sáu dòng Bảng 1, sử dụng W = (0,30; 0,40; 0,20; 0,10), lấy nghịch đảo khoảng cách trước khi chuẩn hóa:

| Hạng | Mã | D+ | D− | C tính lại | C trong PDF |
| --- | --- | --- | --- | --- | --- |
| 1 | VL06 | 0,074205 | 0,123731 | 0,625105 | 0,625 |
| 2 | VL03 | 0,078695 | 0,115424 | 0,594605 | 0,595 |
| 3 | VL05 | 0,086868 | 0,086579 | 0,499166 | 0,499 |
| 4 | VL01 | 0,098013 | 0,087628 | 0,472030 | 0,472 |
| 5 | VL02 | 0,119243 | 0,061136 | 0,338929 | 0,339 |
| 6 | VL04 | 0,146997 | 0,066389 | 0,311122 | 0,311 |

Với W' = (0,20; 0,55; 0,15; 0,10), VL03 đạt 0,706556 và VL06 đạt 0,614467, khớp số làm tròn trong báo cáo. Không có cơ sở kết luận Bảng 2 sai phép tính.

Nếu giữ dữ liệu và W nhưng chuẩn hóa trực tiếp khoảng cách rồi lấy min cho lý tưởng tốt, thứ tự trở thành VL03 → VL05 → VL01 → VL06 → VL02 → VL04. Chỉ số của VL03 khi đó là 0,660221. Đây là bằng chứng việc đổi quy tắc biến đổi có thể đổi thứ hạng; không thể thay công thức mà giữ nguyên Bảng 2.

**Cách sửa:** dùng nhất quán biến thể đang triển khai trong ứng dụng, mô tả rõ lợi ích/chi phí và thay ví dụ bằng mục 5 của tài liệu này. Nếu giữ ví dụ cũ để dạy phép tính, phải ghi rõ đó là một biến thể khác và không coi là kết quả ứng dụng.

### 3.2. Ràng buộc bắt buộc và cơ chế nới lỏng

Tại `backend/services/dss_engine.py:600`, bộ lọc chưa loại theo GPA, ngoại ngữ, kinh nghiệm hoặc mức kỹ năng bắt buộc. Những yếu tố này phần lớn được quy thành điểm. Cờ `all_strict_passed` hiện chỉ phản ánh lương, khoảng cách và hình thức làm việc sau bước lọc ngành/cấp độ; không chứng minh đáp ứng toàn bộ yêu cầu tuyển dụng.

Ví dụ tái lập: chạy với student_id = 2. JOB-002 đứng hạng 1, trong khi sinh viên có OOP mức 4, việc yêu cầu mức 5; sinh viên có 5 tháng kinh nghiệm, việc yêu cầu 6 tháng. Vì đây là kỹ năng đã có nhưng chưa đạt mức, biến đếm `mandatory_missing_count` cũng không tăng: chương trình chỉ đếm thiếu hoàn toàn. Khi sửa cần kiểm tra cả thiếu hoàn toàn và chưa đủ mức.

Khi nâng ngưỡng lương của hồ sơ 1 lên 1.000 triệu đồng/tháng, bộ lọc trả về strict_passed_count = 0 nhưng evaluated_pool_count = 12 do tự nới lỏng. Số lượng bổ sung không thể là căn cứ để một phương án vi phạm điều kiện cứng trở thành hợp lệ.

**Đặc tả kiến nghị đã thống nhất:** một việc chỉ tham gia TOPSIS chính khi đạt tất cả điều kiện bắt buộc được áp dụng. Điều kiện năng lực gồm mọi kỹ năng gắn cờ bắt buộc và mức yêu cầu tương ứng, kinh nghiệm, ngoại ngữ và GPA tối thiểu nếu đó là yêu cầu bắt buộc của tin. Điều kiện người dùng gồm ngưỡng lương theo quy ước công bố rõ, giới hạn địa điểm/khoảng cách, hình thức và cấp độ được chấp nhận. Các việc bị loại vẫn có thể phục vụ lộ trình nâng năng lực ở khu vực riêng, kèm lý do và mức thiếu.

Nếu không có phương án, trả về thông báo không tìm thấy việc đáp ứng điều kiện hiện tại, chỉ rõ nhóm điều kiện loại nhiều việc, và để người dùng chủ động thay đổi ưu tiên. Không tự sửa điều kiện cứng để lấp đầy danh sách.

Áp thêm kiểm tra năng lực bắt buộc và thành phố vào các việc đã vượt bộ lọc chặt hiện có cho kết quả sau. Thang điểm và điều kiện dữ liệu chưa được hiệu chuẩn, vì vậy đây là số liệu mô phỏng về hành vi lọc, không phải thống kê thị trường:

| Hồ sơ | Tập đang được ứng dụng xếp hạng | Đủ điều kiện theo quy tắc kiến nghị |
| --- | --- | --- |
| 1 | 124 | 5 |
| 2 | 118 | 6 |
| 3 | 57 | 2 |
| 4 | 124 | 3 |
| 5 | 62 | 9 |
| 6 | 65 | 3 |
| 7 | 28 | 5 |
| 8 | 52 | 2 |
| 9 | 89 | 0 |
| 10 | 60 | 3 |

Hai cột mô tả hai chính sách lọc khác nhau. Các số 0–9 ở cột cuối chưa phải kết quả hiện hành của ứng dụng sau một bản sửa.

### 3.3. AHP: phương pháp xấp xỉ, đầu vào và trọng số thực dùng

Hàm `calculate_ahp` tại dòng 126 dùng chuẩn hóa theo cột và trung bình hàng, sau đó ước lượng lambda_max bằng trung bình các thành phần (Aw)_i / w_i. Đây là cách xấp xỉ thông dụng; báo cáo cần mô tả đúng, không gọi là phép giải chính xác vectơ riêng chính.

```text
b_ij = a_ij / sum_k(a_kj)
w_i = mean_j(b_ij), sau đó chuẩn hóa tổng trọng số bằng 1
lambda_est = mean_i((A w)_i / w_i)
CI = (lambda_est - n) / (n - 1)
CR = CI / RI; với n = 6, RI = 1,24 theo bảng đang dùng
```

Cả năm cấu hình AHP mẫu đều có CR nhỏ hơn 0,01 trong lần kiểm tra. Tuy vậy, ma trận mâu thuẫn trong phép kiểm chứng cho CR = 0,4676 vẫn tạo 124 thứ hạng. Trọng số trực tiếp (-1; 1; 1; 1; 1; 1) được chuẩn hóa thành (-0,25; 0,25; 0,25; 0,25; 0,25; 0,25), vi phạm miền không âm mà báo cáo công bố.

Đầu vào toàn 0, sai số phần tử hoặc có NaN bị thay bằng trọng số AHP trong các trường hợp đã thử. Kiến nghị báo lỗi đầu vào rõ ràng thay vì âm thầm đổi ý định người dùng. Ma trận AHP cần kiểm tra đủ kích thước, số hữu hạn và dương; đường chéo và quy tắc dùng tam giác trên cần công bố. Khi CR không đạt ngưỡng, có thể hiển thị kết quả kiểm tra và gợi ý chỉnh ma trận, nhưng chưa công bố thứ hạng đó như khuyến nghị hợp lệ.

**Phân biệt ba loại trọng số:** `criteria.default_weight` là cấu hình mặc định trong CSDL; trọng số từ cấu hình AHP phụ thuộc ma trận so sánh cặp; `direct_weights` là trọng số ghi đè. Ví dụ trọng số mặc định C1 = 0,28 khác C1 của AHP balanced = 0,2934. Mọi bảng kết quả phải công bố trọng số thực dùng; không thay thế hai nguồn này cho nhau.

Một điểm cần rà soát thêm: hàm lưu phiên tại `backend/main.py:121` lưu `ahp.weights`, trong khi phép xếp hạng có thể sử dụng trọng số trực tiếp. Kiến nghị lưu trọng số thực dùng và nguồn xác lập để có thể tái lập phiên tư vấn.

### 3.4. What-If: sai số gốc và thay đổi tập phương án

Tại `run_dss_pipeline`, kết quả công khai chỉ giữ 30 việc. `run_what_if_simulation` ở dòng 842 lại lập bảng đối chiếu từ chính danh sách đã cắt này. Khi một việc ngoài Top 30 đi vào Top 20 mới, chương trình gán old_rank = null và old_c_star = 0.

Ví dụ: hồ sơ 1, kịch bản bổ sung toàn bộ 65 kỹ năng lên mức 5. JOB-012 từ hạng 49 lên hạng 3. Điểm gốc thực là 0,21007, C1 = 16,92 và C2 = 26,27. Màn hình so sánh nhận điểm gốc 0, C1 gốc 0 và dùng lương mới 34,10 cho cả cột lương cũ. Điểm mới là 0,83880; chênh lệch C đúng theo hai kết quả làm tròn là 0,62873, thay vì 0,83880.

**Cách sửa:** giữ toàn bộ kết quả nội bộ cho cả hai lần tính, ghép theo job_id, sau đó mới giới hạn số dòng hiển thị. Nếu một việc thực sự chưa đủ điều kiện ở kịch bản gốc, dùng trạng thái “mới đủ điều kiện” và để điểm/thứ hạng gốc trống; không gán bằng 0. Nếu chỉ bị cắt khỏi danh sách hiển thị, dùng điểm và hạng gốc thật.

Khi nâng năng lực, C1 của một cặp sinh viên–việc làm có thể tăng, nhưng C* không có bảo đảm luôn tăng vì chuẩn hóa, phương án lý tưởng và tập khả thi có thể thay đổi. Phân tích độ nhạy trọng số nên giữ cố định hồ sơ và tập phương án. Phân tích nâng năng lực nên tách thay đổi điểm thành phần với thay đổi điều kiện tham gia và thứ hạng.

### 3.5. Trường hợp biên và khác biệt giữa hai bộ máy

TOPSIS hiện cho C* = 0,5 khi chỉ có một phương án hoặc mọi vectơ giống nhau. Đây là quy ước cho trường hợp khoảng cách đến cả hai lý tưởng đều bằng 0, không phải kết quả suy ra từ thương số 0/0. Kiến nghị diễn giải “không có cơ sở phân biệt trong tập hiện tại”; các phương án giống nhau nên được hiển thị đồng hạng thay vì tạo cảm giác có khác biệt thực chất. NumPy vẫn phát cảnh báo chia 0 do dùng np.where với cả hai nhánh được tính; nên dùng phép chia có điều kiện.

Cột toàn 0 đã được xử lý để không làm C* mất tính hữu hạn trong phép thử. Tập phương án rỗng đi qua pipeline thường không lỗi, nhưng What-If gây KeyError 'weights' vì truy cập khóa không tồn tại trong ma trận rỗng. Cần giữ cấu trúc đầu ra ổn định và trả danh sách so sánh rỗng kèm giải thích.

Đối chiếu Python với JavaScript cho 10 hồ sơ mặc định: kích thước tập và thứ tự Top 30 giống nhau; một số C2, C3, C6 lệch 0,01; chênh lệch C* lớn nhất trong các Top 30 kiểm tra là 0,00018. Điều này chưa chứng minh mọi đầu vào đều tương đương. Đầu vào so sánh cặp 0 còn cho trọng số khác nhau: Python cho (0,1; 0,9), JavaScript cho (0,5; 0,5). JavaScript cũng dùng toán tử || khiến RI = 0 của n = 1, 2 bị thay bằng 1,24. Đây là lỗi xử lý đầu vào/quy mô phụ, không ảnh hưởng trực tiếp ma trận 6×6 mẫu hợp lệ.

Kiến nghị thống nhất kiểm tra đầu vào và quy tắc làm tròn; giữ độ chính xác trong tính toán, chỉ làm tròn khi trình bày. Nếu tiếp tục làm tròn trung gian để giữ tương thích với ứng dụng hiện tại, phải công bố quy tắc đó và dùng sai số chấp nhận phù hợp khi kiểm thử.

## 4. Chuẩn hóa mô hình sáu tiêu chí

### 4.1. Bảng tiêu chí cần thay cho mục 2.3

| Mã | Nội dung đang được ứng dụng lượng hóa | Miền/đơn vị | Chiều | Trọng số mặc định CSDL |
| --- | --- | --- | --- | --- |
| C1 | Độ khớp kỹ năng chuyên môn | Điểm; mã hiện tại chặn trong [8;100] | Lợi ích | 0,28 |
| C2 | Mức lương nội suy theo năng lực giả định | Triệu đồng/tháng | Lợi ích | 0,22 |
| C3 | Phù hợp ngành, GPA, ngoại ngữ và kinh nghiệm | Điểm tổng hợp từ thang 10 | Lợi ích | 0,16 |
| C4 | Đào tạo và phát triển | Điểm [1;10] | Lợi ích | 0,15 |
| C5 | Phúc lợi và điểm đánh giá doanh nghiệp | Điểm [1;10] | Lợi ích | 0,10 |
| C6 | Chi phí tổng hợp đi lại và áp lực làm thêm | Điểm [1;10] theo quy tắc mô phỏng | Chi phí | 0,09 |

Trong PDF, G1 là kỹ năng, G2 là thu nhập, nhưng thứ tự Bảng 1 lại đặt lương trước kỹ năng. Khi chuyển sang C1–C6 cần dùng mã tiêu chí làm khóa đối chiếu và luôn ghi thứ tự của vectơ trọng số.

### 4.2. Các công thức lượng hóa cần công bố và nhận xét

**C1 — kỹ năng.** Gọi l là mức sinh viên, q là mức yêu cầu và p là trọng số kỹ năng. Hệ số đáp ứng h hiện được tính như sau:

```text
nếu l >= q: h = min(1,08; 1 + 0,04(l - q))
nếu 0 < l < q: h = 0,85 l/q
nếu l = 0: h = 0
raw = 100 sum(p h) / sum(p); nếu không có yêu cầu kỹ năng, raw = 50
C1 = clip(raw * 0,86^M; 8; 100)
```

M là số kỹ năng bắt buộc thiếu hoàn toàn trong mã hiện tại. Điểm sàn 8 khiến hồ sơ không có kỹ năng vẫn nhận điểm dương. Thưởng vượt mức và hệ số phạt là thiết kế của nhóm, không phải công thức AHP/TOPSIS. Với quy tắc lọc cứng kiến nghị, kiểm tra l >= q cho mọi kỹ năng bắt buộc diễn ra trước công thức chấm điểm; không dùng hệ số phạt để thay cho điều kiện hợp lệ.

**C3 — hồ sơ.** Đặt a là độ phù hợp ngành, g là điểm GPA quy đổi, e là điểm ngoại ngữ và t là điểm kinh nghiệm. Mã dùng C3 = 0,40a + 0,25g + 0,20e + 0,15t. Độ phù hợp ngành lấy từ ma trận do nhóm đặt; các điểm còn lại dùng quy tắc tăng/giảm quanh ngưỡng yêu cầu và chặn trong miền quy định. Bằng chứng JSON có bảng phân rã cho từng việc trong ví dụ. Cần giải thích nguồn ma trận ngành và ý nghĩa từng hệ số. Phần điểm cho người chưa đạt ngưỡng không thể thay điều kiện sàng lọc bắt buộc.

**C2 — lương.** Hệ số năng lực f = clip(0,65 C1/100 + 0,35 C3/10; 0; 1); C2 = salary_min + (salary_max − salary_min)f. Công thức này khác trung điểm khoảng lương trong PDF. Chưa có dữ liệu chứng minh nhà tuyển dụng trả lương theo công thức trên; vì vậy nên gọi là “mức lương ước tính theo quy tắc mô phỏng”, không mô tả như dự báo mức offer. Kỹ năng và học vấn được tính thêm qua C2, tạo nguy cơ nhấn mạnh lặp các yếu tố đã có trong C1/C3. Nên kiểm tra độ nhạy với phương án dùng trung điểm lương cố định để thấy ảnh hưởng.

**C4 — đào tạo.** Điểm training_score được cộng 0,3 khi sinh viên có không quá 4 tháng kinh nghiệm và việc ở mức Fresher hoặc Management Trainee, sau đó chặn [1;10]. Chú thích mã nhắc Intern nhưng điều kiện thực thi không có Intern; cần thống nhất lời mô tả với biểu thức.

**C5 — phúc lợi.** C5 = clip(0,70 welfare_score + 0,30 × 2 × company_rating; 1; 10). Cần ghi điểm nền là giả lập và tránh suy diễn thành đánh giá có kiểm chứng về doanh nghiệp mang tên thật.

**C6 — chi phí.** Khoảng cách hiệu dụng dùng hệ số 1 cho Onsite, 0,65 cho Hybrid và 0,25 cho Remote. Điểm đi lại = clip(khoảng cách hiệu dụng/2; 1; 10); C6 = 0,45 × điểm đi lại + 0,55 × overtime_pressure_score. Bộ lọc lại dùng 0,70 cho Hybrid và 0 cho Remote. Cần chọn một quy ước nhất quán hoặc giải thích rõ bộ lọc dùng khoảng cách thực, còn điểm tổng hợp phản ánh tần suất đi lại. Khoảng cách trong CSDL là từ khu trung tâm/Bách Khoa, chưa phải khoảng cách tính từ chỗ ở từng sinh viên như PDF mô tả.

Quy tắc lọc lương hiện là salary_max >= ngưỡng kỳ vọng, chỉ chứng minh khoảng lương có thể chạm ngưỡng. Báo cáo cần nói rõ cách hiểu này; không khẳng định mức trả tối thiểu đã được bảo đảm. Nếu muốn bảo đảm lương sàn, phải đổi chính sách và cập nhật ví dụ tương ứng.

### 4.3. Công thức TOPSIS đề nghị dùng thống nhất

Giữ giá trị C6 theo chiều chi phí; không lấy nghịch đảo rồi lại xử lý tiếp như chi phí. Với X có m phương án và 6 tiêu chí:

```text
r_ij = x_ij / sqrt(sum_k(x_kj^2)); v_ij = w_j r_ij
A+_j = max_i(v_ij), A-_j = min_i(v_ij) nếu j là lợi ích
A+_j = min_i(v_ij), A-_j = max_i(v_ij) nếu j là chi phí
D+_i = sqrt(sum_j((v_ij - A+_j)^2))
D-_i = sqrt(sum_j((v_ij - A-_j)^2))
C*_i = D-_i / (D+_i + D-_i)
```

Xếp giảm dần C*. Với cột toàn 0, ứng dụng giữ cột chuẩn hóa bằng 0. Trường hợp tổng khoảng cách bằng 0 cần công bố quy ước riêng. Khi so sánh SAW, cần nêu mã hiện tại dùng chuẩn hóa min–max, lợi ích tăng và chi phí giảm; khác biệt thứ hạng giữa SAW và TOPSIS không tự động chứng minh thuật toán nào đúng hơn.

## 5. Ví dụ sáu tiêu chí có thể đưa vào báo cáo

Ví dụ sau giữ nguyên hồ sơ và công thức lượng hóa của ứng dụng, bổ sung kiểm tra điều kiện bắt buộc đã thống nhất. **Đây là kết quả minh họa theo đặc tả kiến nghị; ứng dụng hiện hành chưa áp dụng bộ lọc này.** Các doanh nghiệp mang tên thật trong dữ liệu mẫu không đồng nghĩa các mức lương, điểm số hoặc vị trí là thông tin tuyển dụng được xác minh.

<!-- BEGIN GENERATED EXAMPLE -->

### 5.1. Hồ sơ, dữ liệu và tập khả thi

Hồ sơ số 2: ngành IT2; GPA 3,18/4; ngoại ngữ bậc 4; kinh nghiệm 5 tháng; lương mong muốn tối thiểu 12 triệu đồng/tháng; Hà Nội; tối đa 12 km theo khoảng cách hiệu dụng của bộ lọc; chấp nhận mọi hình thức làm việc. Cấu hình AHP: income_focused.

Kỹ năng được dùng nguyên từ dữ liệu: Java: 4/5; Spring Boot: 4/5; Golang: 3/5; SQL & Cơ sở dữ liệu: 4/5; Cấu trúc dữ liệu & Giải thuật: 4/5; Lập trình Hướng đối tượng (OOP): 4/5; RESTful API / GraphQL: 4/5; Docker & Containerization: 3/5; Redis / Elasticsearch / Message Queue: 3/5; Git / GitHub / GitLab CI: 4/5; Tiếng Anh Giao tiếp & Đọc hiểu Tài liệu: 4/5.

Ứng dụng hiện xếp hạng 118 việc cho hồ sơ này. Áp thêm điều kiện bắt buộc theo mục 3.2 còn JOB-001, JOB-003, JOB-005, JOB-006, JOB-007 và JOB-008. Cả sáu cùng nhóm Fresher Backend Engineer (Java Spring Boot), lần lượt gắn với Viettel, Techcombank, MB Bank, FPT Software, CMC và MISA trong bộ dữ liệu mô phỏng.

### 5.2. Ma trận AHP và trọng số

Thứ tự hàng/cột là C1, C2, C3, C4, C5, C6. Các phân số dưới đây giữ đúng giá trị đầu vào:

| Mã | C1 | C2 | C3 | C4 | C5 | C6 |
| --- | --- | --- | --- | --- | --- | --- |
| C1 | 1 | 1/2 | 2 | 2 | 3 | 4 |
| C2 | 2 | 1 | 3 | 3 | 4 | 5 |
| C3 | 1/2 | 1/3 | 1 | 1 | 2 | 5/2 |
| C4 | 1/2 | 1/3 | 1 | 1 | 2 | 5/2 |
| C5 | 1/3 | 1/4 | 1/2 | 1/2 | 1 | 3/2 |
| C6 | 1/4 | 1/5 | 2/5 | 2/5 | 2/3 | 1 |

Thuật toán chuẩn hóa cột–trung bình hàng cho lambda ước lượng = 6,0443; CI = 0,0089; CR = 0,0071 theo cách làm tròn hiển thị của ứng dụng. Bộ trọng số trả về ở bốn chữ số thập phân có tổng 1,0001; TOPSIS chuẩn hóa lại tổng về 1. Đây là hành vi hiện tại được giữ để ví dụ tái lập được; kiến nghị lâu dài là giữ độ chính xác nội bộ.

| Loại trọng số | C1 | C2 | C3 | C4 | C5 | C6 |
| --- | --- | --- | --- | --- | --- | --- |
| AHP hiển thị | 0,2325 | 0,3661 | 0,1332 | 0,1332 | 0,0775 | 0,0576 |
| Thực dùng | 0,232476752 | 0,366063394 | 0,133186681 | 0,133186681 | 0,077492251 | 0,057594241 |

### 5.3. Ma trận quyết định X và chuẩn hóa

| Mã | C1 | C2 | C3 | C4 | C5 | C6 |
| --- | --- | --- | --- | --- | --- | --- |
| JOB-001 | 100,00 | 18,55 | 9,47 | 8,50 | 8,86 | 5,05 |
| JOB-003 | 100,00 | 19,06 | 9,47 | 8,60 | 8,17 | 4,35 |
| JOB-005 | 100,00 | 18,07 | 9,47 | 8,40 | 8,12 | 6,20 |
| JOB-006 | 100,00 | 19,65 | 9,47 | 8,50 | 7,78 | 5,51 |
| JOB-007 | 100,00 | 18,07 | 9,47 | 8,00 | 8,35 | 5,82 |
| JOB-008 | 100,00 | 18,93 | 9,47 | 8,30 | 8,13 | 4,76 |

C1 và C3 bằng nhau trên cả sáu dòng, nên không phân biệt thứ hạng trong riêng tập này. Ví dụ vẫn kiểm tra đầy đủ sáu cột, nhưng không chứng minh tác động của mọi tiêu chí trên một tập việc đa dạng. Nên bổ sung một hồ sơ khác khi đánh giá độ nhạy rộng hơn.

| Chuẩn cột | C1 | C2 | C3 | C4 | C5 | C6 |
| --- | --- | --- | --- | --- | --- | --- |
| sqrt(sum x²) | 244,948974 | 45,879225 | 23,196668 | 20,540448 | 20,187390 | 13,029010 |

Ma trận R dưới đây được làm tròn sáu chữ số để trình bày; phép tính dùng giá trị chưa làm tròn:

| Mã | C1 | C2 | C3 | C4 | C5 | C6 |
| --- | --- | --- | --- | --- | --- | --- |
| JOB-001 | 0,408248 | 0,404322 | 0,408248 | 0,413818 | 0,438888 | 0,387597 |
| JOB-003 | 0,408248 | 0,415439 | 0,408248 | 0,418686 | 0,404708 | 0,333870 |
| JOB-005 | 0,408248 | 0,393860 | 0,408248 | 0,408949 | 0,402231 | 0,475861 |
| JOB-006 | 0,408248 | 0,428298 | 0,408248 | 0,413818 | 0,385389 | 0,422902 |
| JOB-007 | 0,408248 | 0,393860 | 0,408248 | 0,389475 | 0,413625 | 0,446695 |
| JOB-008 | 0,408248 | 0,412605 | 0,408248 | 0,404081 | 0,402727 | 0,365339 |

### 5.4. Ma trận có trọng số và hai lý tưởng

| Mã | C1 | C2 | C3 | C4 | C5 | C6 |
| --- | --- | --- | --- | --- | --- | --- |
| JOB-001 | 0,094908 | 0,148008 | 0,054373 | 0,055115 | 0,034010 | 0,022323 |
| JOB-003 | 0,094908 | 0,152077 | 0,054373 | 0,055763 | 0,031362 | 0,019229 |
| JOB-005 | 0,094908 | 0,144178 | 0,054373 | 0,054467 | 0,031170 | 0,027407 |
| JOB-006 | 0,094908 | 0,156784 | 0,054373 | 0,055115 | 0,029865 | 0,024357 |
| JOB-007 | 0,094908 | 0,144178 | 0,054373 | 0,051873 | 0,032053 | 0,025727 |
| JOB-008 | 0,094908 | 0,151040 | 0,054373 | 0,053818 | 0,031208 | 0,021041 |

| Lý tưởng | C1 | C2 | C3 | C4 | C5 | C6 |
| --- | --- | --- | --- | --- | --- | --- |
| A+ | 0,094908 | 0,156784 | 0,054373 | 0,055763 | 0,034010 | 0,019229 |
| A− | 0,094908 | 0,144178 | 0,054373 | 0,051873 | 0,029865 | 0,027407 |

C6 là chi phí nên A+ chọn giá trị nhỏ nhất; C1–C5 là lợi ích nên A+ chọn lớn nhất.

### 5.5. Kết quả TOPSIS và đối chiếu SAW

| Hạng | Mã | D+ | D− | C* | SAW |
| --- | --- | --- | --- | --- | --- |
| 1 | JOB-003 | 0,005401 | 0,012110 | 0,691544 | 0,813797 |
| 2 | JOB-006 | 0,006626 | 0,013369 | 0,668630 | 0,864197 |
| 3 | JOB-008 | 0,006923 | 0,009654 | 0,582375 | 0,701450 |
| 4 | JOB-001 | 0,009329 | 0,008259 | 0,469582 | 0,701156 |
| 5 | JOB-005 | 0,015348 | 0,002904 | 0,159086 | 0,478850 |
| 6 | JOB-007 | 0,014836 | 0,002758 | 0,156776 | 0,418392 |

JOB-003 đứng đầu TOPSIS với C* = 0,691544. Ví dụ tính một dòng: 0,012109890 / (0,005401498 + 0,012109890) ≈ 0,691544. Trong tập này JOB-003 có C6 tốt nhất và C4 cao nhất; JOB-006 có C2 cao nhất. SAW min–max xếp JOB-006 đầu với điểm 0,864197, còn JOB-003 có 0,813797. Khác biệt phản ánh phép chuẩn hóa và tổng hợp khác nhau; cần giải thích thay vì coi là lỗi số học.

### 5.6. Kịch bản độ nhạy giữ cố định dữ liệu

Giữ nguyên hồ sơ, sáu phương án và X; chỉ đổi trọng số sang cấu hình growth_focused. Kết quả TOPSIS:

| Hạng | Mã | C* |
| --- | --- | --- |
| 1 | JOB-003 | 0,792163 |
| 2 | JOB-001 | 0,659022 |
| 3 | JOB-008 | 0,610258 |
| 4 | JOB-006 | 0,533257 |
| 5 | JOB-005 | 0,312662 |
| 6 | JOB-007 | 0,203706 |

JOB-003 giữ hạng 1; JOB-001 từ hạng 4 lên hạng 2, JOB-006 từ hạng 2 xuống hạng 4. Nhận xét phù hợp là thứ tự ưu tiên thay đổi khi phân bổ trọng số thay đổi; chưa có căn cứ suy luận xác suất được tuyển hoặc mức lương thực nhận từ các điểm này.

<!-- END GENERATED EXAMPLE -->

## 6. Cơ sở dữ liệu, dữ liệu mô phỏng và sơ đồ

### 6.1. ERD cần bám vào lược đồ SQL đang có

Chín bảng thực tế gồm majors, skills, companies, jobs, job_skills, student_profiles, student_skills, criteria và dss_sessions. Không có hai bảng BO_UU_TIEN và TRONG_SO như Hình 2 của PDF. Việc lưu ma trận và trọng số đang nằm trong các trường JSON của dss_sessions; criteria là cấu hình mô hình được chương trình đọc, chưa có khóa ngoại nối từng tiêu chí tới một dòng trọng số phiên.

Hai bảng liên kết job_skills và student_skills dùng id làm khóa chính và UNIQUE trên cặp khóa ngoại, không dùng khóa chính ghép như PDF mô tả. Có thể dùng cả hai thiết kế trong lý thuyết, nhưng mô tả triển khai phải đúng thiết kế thực tế.

![ERD đối chiếu từ lược đồ SQL hiện hành](assets/erd.png)

Hình A. Các mũi nối ghi 1:N. Phía bảng con lưu khóa ngoại; không suy ra mọi bản ghi cha bắt buộc có ít nhất một bản ghi con. student_id của dss_sessions cho phép NULL. criteria đang được bộ máy tính toán truy xuất, chưa có quan hệ khóa ngoại với phiên tư vấn.

Các trường nguồn tin, ngày thu thập, thời hạn tuyển dụng, trạng thái còn hiệu lực và minh chứng kỹ năng có trong thiết kế PDF nhưng chưa có đầy đủ trong SQL thực tế. Tiền lương trong SQL là NOT NULL, nên trường hợp “thỏa thuận/thiếu lương” chưa được lưu theo cấu trúc PDF mô tả. Ràng buộc lương không âm và salary_min <= salary_max cũng chưa được khai báo bằng CHECK trong bảng jobs. Cần ghi đây là yêu cầu dự kiến hoặc kiến nghị bổ sung, không khẳng định đã được thực thi. Yêu cầu tổng trọng số bằng 1 phải được kiểm soát ở tầng xử lý hoặc cơ chế phù hợp; không chỉ nêu chung là CSDL tự bảo đảm.

### 6.2. Công bố dữ liệu và khả năng tái lập

| Đối tượng | Số bản ghi kiểm đếm |
| --- | --- |
| Ngành / majors | 8 |
| Kỹ năng / skills | 65 |
| Doanh nghiệp / companies | 25 |
| Việc làm / jobs | 153 |
| Yêu cầu kỹ năng / job_skills | 852 |
| Hồ sơ / student_profiles | 10 |
| Kỹ năng sinh viên / student_skills | 87 |
| Tiêu chí / criteria | 6 |

Giữ nhãn dữ liệu mô phỏng, giải thích cách xây dựng và nêu seed sinh dữ liệu 2026 trong mã. Không thay 18 dòng dữ liệu nhỏ trong báo cáo bằng 153 dòng liên tục; nên đưa bảng thống kê, một ví dụ đại diện và đường dẫn/phụ lục dữ liệu đầy đủ. Nếu đổi tên doanh nghiệp thành mã ẩn danh, phải ánh xạ nhất quán tên trong bảng, hình, ví dụ và ảnh giao diện.

Trạng thái triển khai nên chia rõ: đã có xử lý AHP/TOPSIS, điểm SAW và What-If; quy tắc lọc bắt buộc cần sửa; thông tin xác minh nguồn tuyển dụng và dữ liệu thiếu còn cần bổ sung. Đây là cách trình bày phù hợp cho báo cáo giữa kỳ và tránh mô tả tính năng dự kiến như kết quả hoàn thành.

### 6.3. Lưu đồ trợ giúp quyết định đề xuất

![Luồng xử lý theo chính sách điều kiện bắt buộc được kiến nghị](assets/luong_xu_ly.png)

Hình B. Hai nhóm đầu ra tách biệt: bảng xếp hạng các việc đủ điều kiện và lộ trình cho những việc cần bổ sung năng lực. Trọng số/điều kiện là tham số điều khiển người dùng đặt; việc ưu tiên ứng tuyển là quyết định cuối cùng; C* và thứ hạng là kết quả mô hình.

Hình B là lưu đồ xử lý bổ sung, không thay thế trực tiếp lưu đồ ảnh hưởng ở mục 2.2. Với lưu đồ ảnh hưởng, cần giữ ký hiệu nhất quán cho biến quyết định, dữ liệu/bối cảnh và biến kết quả; ghi chú chiều mũi tên là quan hệ thông tin hay quan hệ tính toán. Bài toán hiện dùng dữ liệu xác định, nên không suy diễn các nút bối cảnh thành mô hình xác suất khi chưa có phân phối hay giả định tương ứng.

## 7. Nhận xét lời văn và các đoạn thay thế

### 7.1. Nhận xét chung về cách viết

Lời văn của PDF tương đối trang trọng, ít lỗi chính tả rõ rệt; không cần viết lại toàn bộ bằng những câu dài hơn. Điểm cần cải thiện là tăng thông tin kiểm chứng được: thay phát biểu chung bằng công thức, điều kiện hoặc số liệu; gom các ý lặp về dữ liệu mô phỏng; dùng thống nhất “tiêu chí”, “phương án”, “ràng buộc cứng”, “trọng số” và “chỉ số tương tự tương đối”.

Các đoạn nói về nguồn dữ liệu, quyền quyết định của sinh viên và giới hạn xác suất tuyển dụng là phù hợp. Chỉ cần đặt mỗi ý ở vị trí chính và dẫn lại khi cần. Phân biệt thì của động từ: “đề xuất/cần bổ sung” cho thiết kế, “đã triển khai/đã tính” khi có chứng cứ trong chương trình và kết quả thực thi.

### 7.2. Các thay thế ngắn, đúng ngữ cảnh

| Vị trí / cách viết | Đề xuất thay |
| --- | --- |
| Trang 3: “Nghiên cứu xác định mô hình…” | “Báo cáo đề xuất mô hình hỗ trợ sinh viên tốt nghiệp xếp hạng các vị trí tuyển dụng theo năng lực và ưu tiên cá nhân.” |
| Trang 5–6: O = f(cv, uv) nhưng chưa nối với thuật toán | Giữ mô hình tổng quát nếu học phần yêu cầu; bổ sung: “Trong tập khả thi, phương án được ưu tiên là phương án có C* lớn nhất; trường hợp đồng hạng cần trình bày đồng hạng hoặc nêu quy tắc xử lý.” |
| Trang 12: chỉ nói dữ liệu 0 đòi hỏi quy tắc phù hợp | Nêu quy tắc thực thi: chuẩn hóa trực tiếp; cột toàn 0 giữ bằng 0; công bố quy ước khi tổng khoảng cách bằng 0. |
| Trang 13–14: “mức đóng góp của từng tiêu chuẩn” | “Giá trị từng tiêu chí, trọng số đang sử dụng và khoảng cách đến các phương án lý tưởng.” |
| Các phần dùng “mức thu nhập kỳ vọng” cho nội suy | “Mức lương ước tính theo quy tắc mô phỏng”; phân biệt với mức lương tối thiểu sinh viên mong muốn. |
| Từ khóa “bảng quyết định” ở trang 3 | Bỏ nếu không thực sự trình bày bảng quy tắc quyết định; thêm AHP nếu báo cáo cập nhật phương pháp. Ma trận quyết định TOPSIS không mặc nhiên là bảng quy tắc. |
| Tên đề tài trên bìa dùng dấu ngoặc | Thống nhất một tên, ví dụ “Hệ trợ giúp quyết định hỗ trợ sinh viên tốt nghiệp lựa chọn việc làm”. |

### 7.3. Đoạn thay thế cho phần phương pháp trong tóm tắt

> Mô hình kết hợp sàng lọc điều kiện bắt buộc với AHP để xác lập trọng số và TOPSIS để xếp hạng các vị trí tuyển dụng. Sáu tiêu chí đánh giá gồm độ khớp kỹ năng, mức lương ước tính theo quy tắc mô phỏng, mức phù hợp hồ sơ, cơ hội đào tạo, phúc lợi và chi phí tổng hợp đi lại–áp lực làm việc. Báo cáo trình bày dữ liệu mô phỏng, công thức lượng hóa, phép kiểm tra tính nhất quán của trọng số và một ví dụ tính toán có thể tái lập. Kết quả phục vụ so sánh phương án trong điều kiện và tập dữ liệu đã xác định.

Đoạn này mô tả mô hình mục tiêu sau khi sửa; trước khi dùng cần bảo đảm cơ chế lọc bắt buộc được thực hiện hoặc ghi rõ đó là phần kiến nghị cần hoàn thiện.

### 7.4. Đoạn thay thế cho mục ràng buộc

> Tập khả thi gồm các vị trí đáp ứng đồng thời điều kiện bắt buộc của nhà tuyển dụng và các giới hạn do sinh viên xác lập. Với kỹ năng được đánh dấu bắt buộc, mức năng lực của sinh viên phải không thấp hơn mức yêu cầu. Việc vi phạm điều kiện bắt buộc không được bù trừ bằng điểm ở tiêu chí khác. Các vị trí chưa đủ điều kiện được trình bày riêng cùng khoảng thiếu năng lực để hỗ trợ lập kế hoạch học tập; chúng không tham gia bảng xếp hạng ứng tuyển chính.

Nên thêm một bảng quyết định thực sự: điều kiện, phép kiểm tra, xử lý khi thiếu dữ liệu, lý do loại và phạm vi cho phép điều chỉnh. Thông tin chưa được xác minh phải có trạng thái riêng; không tự kết luận đáp ứng chỉ vì trường dữ liệu bị thiếu.

### 7.5. Đoạn thay thế cho nhận xét thực nghiệm và kết luận

> Ví dụ trên dữ liệu mô phỏng cho thấy mô hình tạo được thứ tự ưu tiên và cho phép quan sát ảnh hưởng của trọng số đối với các phương án. Kết quả phụ thuộc vào tập khả thi, quy tắc lượng hóa và cấu hình ưu tiên. Các hệ số đánh giá hiện là giả định thiết kế, chưa được hiệu chuẩn bằng khảo sát người dùng hoặc dữ liệu tuyển dụng thực. Vì vậy, kết quả minh họa xác nhận khả năng vận hành của quy trình tính toán, chưa đủ để kết luận hệ thống cải thiện hiệu quả tìm việc ngoài thực tế.

## 8. Chỉnh trình bày và tài liệu tham khảo

### 8.1. Những lỗi đã quan sát trên PDF

| Vị trí | Hiện trạng | Thao tác chỉnh cụ thể |
| --- | --- | --- |
| Trang 1 | Trang trắng hoàn toàn | Kiểm tra ngắt trang/ngắt đoạn trước bìa và xóa phần tạo trang trắng. |
| Trang 2 | Nhóm, mã lớp để trống; chưa có thời gian | Điền theo thông tin thật của nhóm; bổ sung địa điểm, tháng/năm theo mẫu học phần. Không tự suy đoán mã lớp. |
| Trang 5–6 | Chỉ số dưới ở tập phương án và hàm mục tiêu thiếu/hiện ô vuông | Soạn bằng Equation; dùng cùng hệ ký hiệu, kiểm tra font được nhúng sau xuất PDF. |
| Trang 12–13 | Bảng 1 có tiêu đề và một dòng ở trang trước, phần còn lại ở trang sau | Chuyển thành bảng thực; giữ cả bảng cùng trang nếu đủ chỗ, hoặc lặp hàng tiêu đề khi bảng dài. |
| Trang 13 | Bảng 2 trình bày như văn bản đơn cách | Dựng bảng; căn cột số, đặt đơn vị trong đầu cột và dùng số chữ số thập phân nhất quán. |
| Hình 1–2 | Chữ trong hình nhỏ hơn nội dung; ERD có đường nối khó theo dõi | Xuất SVG hoặc ảnh độ phân giải đủ cao; tăng chữ và bố trí đường nối rõ; sửa nội dung trước khi thay hình. |
| Toàn tài liệu | Chưa có mục lục, số trang; đang dùng khổ Letter | Mặc định A4 nếu không có mẫu riêng; tạo heading thật, mục lục tự động và số trang. |

Chuẩn trình bày mặc định đề nghị: Times New Roman 13; giãn dòng 1,5; lề trái 3 cm, phải 2 cm, trên/dưới 2,5 cm; bảng có thể dùng 10,5–11,5 để vừa trang. Đây là cấu hình đề xuất khi chưa có mẫu, không phải khẳng định quy định chính thức của HUST. Caption bảng đặt trên, caption hình đặt dưới; tiêu đề theo cùng cấp; hạn chế dòng trống thủ công để tạo khoảng cách. Dùng tùy chọn giữ tiêu đề với đoạn tiếp theo và tránh dòng lẻ đầu/cuối trang.

Phần công thức nên có số hiệu cho công thức được dẫn lại, định nghĩa biến ngay sau lần xuất hiện đầu và phân biệt chỉ số phương án i, tiêu chí j, kỹ năng k. Không cần viết hoa tùy ý tên tiêu chí trong thân bài. Tên tiếng Anh chỉ cần khai triển ở lần đầu, sau đó dùng thuật ngữ hoặc chữ viết tắt thống nhất.

### 8.2. Nguồn học thuật và cách dẫn

Bổ sung trích dẫn ngay tại phần giải thích AHP và TOPSIS. Nên dùng một kiểu thống nhất, chẳng hạn tác giả–năm hoặc [1], [2]. Không đưa tài liệu vào danh mục nếu không sử dụng trong nội dung.

1. Saaty, T. L. (2008). Decision making with the analytic hierarchy process. International Journal of Services Sciences, 1(1), 83–98. DOI: [10.1504/IJSSCI.2008.017590](https://doi.org/10.1504/IJSSCI.2008.017590).
2. Hwang, C.-L., & Yoon, K. (1981). Multiple Attribute Decision Making: Methods and Applications: A State-of-the-Art Survey. Springer. DOI: [10.1007/978-3-642-48318-9](https://link.springer.com/book/10.1007/978-3-642-48318-9).
3. Trần Đình Khang. Hệ trợ giúp quyết định. Tài liệu giảng dạy, Đại học Bách khoa Hà Nội. Điền năm/phiên bản theo tài liệu thực dùng; không tự đặt năm.

Tài liệu Turban hiện ghi năm 2007 với tên Decision Support Systems and Intelligent Systems. Trang bản quyền của ấn bản 7 mang tên này ghi ©2005; cần đối chiếu bản đang dùng trước khi sửa, vì năm in lại có thể khác. Nếu thực sự sử dụng ấn bản 7, có thể trình bày Turban, E., Aronson, J. E., & Liang, T.-P. (2005). Decision Support Systems and Intelligent Systems (7th ed.). Pearson/Prentice Hall. Bằng chứng trực tiếp là [trang bản quyền của sách](https://jcer.in/jcer-docs/E-Learning/Digital%20Library%20/E-Books/Decision-support-system-and-intelligent-system-on_liang_2005.pdf). Không tự ghép năm của một ấn bản với tên và danh sách tác giả của ấn bản khác.

## 9. Kế hoạch sửa và tiêu chí nghiệm thu

### 9.1. Trình tự sửa có thể giao cho nhóm thực hiện

1. Chốt một đặc tả: C1–C6, AHP xấp xỉ, TOPSIS xử lý trực tiếp tiêu chí chi phí, điều kiện bắt buộc và cách hiểu ngưỡng lương. Lập bảng ánh xạ mục báo cáo với chức năng hiện có và phần cần sửa.
2. Hoàn thiện các kiến nghị mã nguồn F02, F04–F06 và F11 ở cả Python và JavaScript; giữ kết quả đầy đủ cho so sánh và lưu trọng số thực dùng. Gắn trạng thái rõ cho việc chưa đủ điều kiện.
3. Cập nhật bảng dữ liệu, ERD và ví dụ sáu tiêu chí. Công bố dữ liệu là giả lập và đánh dấu hệ số tự thiết kế.
4. Chỉnh tóm tắt, phương pháp, nhận xét thực nghiệm và kết luận theo đúng phần đã triển khai; bổ sung trích dẫn.
5. Chỉnh bìa, công thức, bảng, hình và phân trang; xuất PDF rồi kiểm tra trực quan từng trang.

Việc sửa ứng dụng ở bước 2 là kiến nghị từ đợt đánh giá này. Bộ tài liệu nhận xét không được hiểu là bằng chứng các lỗi ứng dụng đã được khắc phục.

### 9.2. Ma trận kiểm chứng và tình trạng hiện tại

| Kịch bản | Kết quả đã quan sát | Tiêu chí cho bản sửa |
| --- | --- | --- |
| Bảng 2 PDF và thay trọng số | Đạt, số làm tròn khớp | Khi thay biến thể, tính lại toàn bộ bảng và ghi công thức tương ứng. |
| 4 kiểm thử có sẵn | Đạt | Tiếp tục đạt; điều chỉnh yêu cầu “hơn 5 việc/hồ sơ” nếu chuyển sang lọc cứng, vì số việc hợp lệ có thể thấp hoặc bằng 0. |
| Kỹ năng bắt buộc chưa đủ mức; thiếu kinh nghiệm | Chưa đạt chính sách lọc cứng | Không xuất hiện trong bảng xếp hạng chính; có lý do loại và mức thiếu. |
| Lương tối thiểu không thể đáp ứng | Chưa đạt: vẫn có 12 việc do nới lỏng | Tập khả thi rỗng; thông báo rõ; chỉ thay điều kiện khi người dùng chủ động chỉnh. |
| Trọng số âm, toàn 0, sai độ dài, không hữu hạn | Chưa đạt kiểm tra đầu vào | Từ chối rõ đầu vào không hợp lệ; không tự thay bộ trọng số mà không thông báo. |
| AHP mâu thuẫn CR cao | Phát hiện được nhưng vẫn xếp hạng | Hiển thị CR/gợi ý; chưa chấp nhận khuyến nghị chính thức từ ma trận không đạt. |
| Một phương án, các phương án giống nhau | Điểm 0,5; có cảnh báo chia 0 | Giá trị hữu hạn, quy ước công bố rõ, không cảnh báo; xử lý đồng hạng rõ. |
| Cột toàn 0 | Giá trị hữu hạn trong phép thử | Tiếp tục ổn định; cột không có thông tin không tạo khác biệt giả. |
| Không có phương án trong What-If | Chưa đạt: KeyError 'weights' | Đầu ra rỗng ổn định, không lỗi truy cập khóa. |
| Việc ngoài Top 30 gốc vào Top 20 mới | Chưa đạt: mất điểm gốc | So sánh với hạng/điểm gốc đầy đủ theo job_id. |
| Việc mới đủ điều kiện sau nâng năng lực | Chưa tách trạng thái đúng | Ghi “mới đủ điều kiện”; điểm gốc để trống, không gán 0. |
| Python và JavaScript | Cùng Top 30 trên 10 hồ sơ; điểm chưa trùng hoàn toàn | Cùng kiểm tra đầu vào, cùng chính sách lọc/làm tròn; sai số công bố trước. |
| Bản PDF sau chỉnh | Chưa áp dụng vào PDF gốc | A4 theo mẫu chọn; không trang trắng thừa, ký tự lỗi, bảng mất đầu cột; mọi tham chiếu đúng. |

Không dùng một kiểm thử chỉ xác nhận “có kết quả” để thay cho kiểm thử đúng nghiệp vụ. Cũng không bắt buộc mọi điểm TOPSIS tăng khi sinh viên học thêm kỹ năng; nên kiểm tra riêng điểm kỹ năng và tính hợp lệ của tập phương án.

## 10. Hồ sơ bằng chứng và cách kiểm tra lại

Trong cùng thư mục có `kiem_chung.py`, `bang_chung.json` và `vi_du_6_tieu_chi.csv`. JSON lưu số liệu, ma trận X/R/V, lý tưởng tốt/xấu, các khoảng cách, kết quả AHP, chênh lệch Python/JavaScript, tình trạng trường hợp biên và mã SHA-256 của các nguồn được kiểm tra. CSV chứa ví dụ sáu tiêu chí với độ chính xác chưa làm tròn để dễ mở trong Excel.

Chạy từ thư mục gốc dự án:

```text
python -B docs/danh_gia/kiem_chung.py
python -B docs/danh_gia/xuat_nhan_xet.py
```

Python cần NumPy, Node.js dùng để kiểm tra bộ máy JavaScript; bước xuất hình dùng Pillow và xuất PDF dùng Microsoft Edge headless nếu có. CSDL được mở chỉ đọc trong các phép tính đối chiếu. Bộ kiểm thử gốc được chạy khi CSDL đã tồn tại. Chương trình kiểm tra mã băm nguồn trước/sau để phát hiện thay đổi ngoài ý muốn.

Đây là nhận xét cho phiên bản được ghi trong bang_chung.json. Khi dữ liệu hay thuật toán thay đổi, cần chạy kiểm chứng lại và cập nhật các nhận xét liên quan; không mặc định các con số của phiên bản này còn đúng. Nhóm và mã lớp cần được điền bằng thông tin thực của người viết báo cáo.
