# CẨM NANG TOÀN TẬP VỀ GIT, QUẢN LÝ DỰ ÁN & XỬ LÝ TÌNH HUỐNG THỰC TẾ (TRÊN ANTIGRAVITY IDE / VS CODE)

> Tài liệu này được thiết kế từ gốc rễ tư duy đến các kịch bản thực chiến hàng ngày của kỹ sư phần mềm: giúp bạn hiểu **bản chất Git**, biết cách **quản lý đồ án cá nhân lẫn dự án doanh nghiệp**, tự tin **xử lý mọi sự cố (conflict, mất code, nhầm nhánh)** và thao tác mượt mà ngay trên **Antigravity IDE / VS Code**.

---

## PHẦN 1. BẢN CHẤT CỦA GIT — HIỂU ĐÚNG TRONG 5 PHÚT

Rất nhiều người học thuộc lòng lệnh Git nhưng vẫn sợ mất code vì chưa hình dung được **4 vùng dữ liệu** mà Git quản lý. Mọi thao tác trong Git thực chất chỉ là di chuyển code qua lại giữa 4 vùng này:

```mermaid
flowchart LR
    W["1. Working Directory<br/>(Thư mục bạn đang gõ code)"]
    S["2. Staging Area (Index)<br/>(Khu vực chuẩn bị đóng gói)"]
    L["3. Local Repository (.git)<br/>(Kho lịch sử trên máy bạn)"]
    R["4. Remote Repository<br/>(GitHub / GitLab trên mạng)"]

    W -- "git add (hoặc dấu +)" --> S
    S -- "git commit" --> L
    L -- "git push" --> R
    R -- "git fetch / git pull" --> L
    L -- "git checkout / git switch" --> W
    S -- "git restore --staged" --> W
```

### Tại sao phải có bước trung gian "Staging Area" (`git add`)?
Giả sử bạn sửa **5 file** (3 file cho tính năng *Tính điểm AHP* và 2 file sửa lỗi *Giao diện CSS*). Nếu không có Staging Area, bạn buộc phải gộp cả 2 việc không liên quan vào chung 1 lần lưu. Nhờ có Staging Area:
- Bạn chọn (`git add`) 3 file AHP $\to$ `git commit -m "feat: hoàn thiện thuật toán AHP"`.
- Sau đó chọn (`git add`) 2 file CSS $\to$ `git commit -m "fix: căn chỉnh lại bảng kết quả"`.
$\Rightarrow$ Lịch sử dự án cực kỳ sạch sẽ, sau này muốn quay lại hoặc tìm lỗi ở đâu chỉ mất vài giây!

### Các khái niệm cốt lõi cần nắm:
| Thuật ngữ | Bản chất dễ hiểu |
| :--- | :--- |
| **Repository (Repo)** | Kho chứa toàn bộ mã nguồn và lịch sử biến đổi của dự án (nằm ẩn trong thư mục `.git`). |
| **Commit** | Một **"bản chụp (snapshot)"** trạng thái toàn bộ dự án tại một thời điểm, có mã định danh duy nhất gồm 40 ký tự (ví dụ `e624bd4...`). |
| **Branch (Nhánh)** | Một **vũ trụ song song** của dự án. Nhánh mặc định là `main`. Khi muốn thử nghiệm tính năng mới mà không sợ làm hỏng code đang chạy tốt trên `main`, bạn tách ra một nhánh mới. |
| **HEAD** | Con trỏ đánh dấu **"Bạn đang đứng ở đâu"** (đang ở nhánh nào, tại commit nào). |
| **Merge vs Rebase** | Hai cách gộp code từ nhánh này sang nhánh khác (sẽ phân tích kỹ ở Phần 2 & 3). |
| **`.gitignore`** | Danh sách các file/thư mục mà Git sẽ **phớt lờ**, không bao giờ đẩy lên mạng (ví dụ: `node_modules/`, `__pycache__/`, `.env` chứa mật khẩu). |

---

## PHẦN 2. QUẢN LÝ DỰ ÁN: ĐỒ ÁN RIÊNG (SOLO) VS MÔI TRƯỜNG CÔNG TY (TEAM)

Cách dùng Git khi làm **project cá nhân / đồ án môn học** khác rất nhiều so với khi **làm việc nhóm hoặc đi làm tại công ty**.

---

### 2.1. Chiến lược cho Dự án Cá nhân / Đồ án Môn học (Solo Project)

Khi làm một mình, mục tiêu lớn nhất là: **Nhanh gọn, không bao giờ mất code, và dễ dàng quay lại phiên bản cũ nếu thử nghiệm thất bại.**

#### Quy tắc vàng cho dự án cá nhân:
1. **Chia nhỏ Commit theo từng bước hoàn chỉnh ("Commit early, Commit often")**:
   - Đừng đợi code xong cả tuần mới commit 1 lần. Mỗi khi hoàn thành 1 chức năng nhỏ và chạy thử không lỗi (khoảng 30–60 phút), hãy commit ngay.
2. **Dùng nhánh khi thử nghiệm thay đổi lớn**:
   - Khi code trên `main` đang chạy ổn định (đủ để nộp cho thầy/cô), nhưng bạn muốn thử đại tu lại giao diện hoặc đổi thuật toán:
   ```bash
   git switch -c thu-nghiem-giao-dien-moi
   ```
   - Nếu làm thành công $\to$ Gộp (`merge`) vào `main`.
   - Nếu làm hỏng bét $\to$ Chỉ cần quay về `main` (`git switch main`) và xóa nhánh thử nghiệm đi. Code gốc trên `main` vẫn nguyên vẹn 100%!
3. **Đánh dấu các cột mốc quan trọng bằng `git tag`**:
   - Khi nộp báo cáo giữa kỳ hoặc hoàn thành bản chạy ổn định, hãy gắn nhãn (Tag) để sau này tìm lại đúng bản đó ngay lập tức:
   ```bash
   git tag -a v1.0-giua-ky -m "Bản nộp báo cáo giữa kỳ môn Hệ trợ giúp quyết định"
   git push origin v1.0-giua-ky
   ```

---

### 2.2. Chiến lược trong Môi trường Làm việc Nhóm & Doanh nghiệp (Team / Enterprise)

Khi có từ 2 người trở lên cùng chạm vào một codebase, **TUYỆT ĐỐI KHÔNG BAO GIỜ code và push thẳng lên nhánh `main`**. Thay vào đó, các công ty áp dụng mô hình **GitHub Flow** hoặc **Git Flow**:

```mermaid
flowchart LR
    M1(("main (v1.0)")) --> M2(("main"))
    M1 --> F1["feature/ahp-matrix<br/>(Bạn code)"]
    F1 --> F2["Commit 1 & 2"]
    F2 -- "Tạo Pull Request (PR)<br/>+ Review Code + Chạy Test" --> M3(("main (v1.1)"))
    M2 --> M3
```

#### Quy trình 6 bước chuẩn tại các công ty công nghệ:
1. **Bước 1 — Đồng bộ nhánh gốc mới nhất về máy**:
   ```bash
   git switch main
   git pull origin main
   ```
2. **Bước 2 — Tạo nhánh riêng cho nhiệm vụ (Task/Ticket) của bạn**:
   Đặt tên nhánh theo quy ước: `<loại>/<tên-ngắn-gọn>`
   - `feature/login-google` (Tính năng mới)
   - `fix/topsis-zero-division` (Sửa lỗi)
   - `docs/update-midterm-report` (Cập nhật tài liệu)
   ```bash
   git switch -c feature/what-if-simulator
   ```
3. **Bước 3 — Code và Commit theo chuẩn Conventional Commits**:
   Viết commit message có tiền tố rõ ràng để cả nhóm đọc lịch sử là hiểu ngay:
   - `feat: thêm biểu đồ radar so sánh top 3 công việc`
   - `fix: sửa lỗi chia cho 0 khi chuẩn hóa ma trận TOPSIS`
   - `refactor: tách hàm tính điểm kỹ năng sang module riêng`
   - `docs: bổ sung sơ đồ ERD vào báo cáo giữa kỳ`
   - `chore: cập nhật thư viện trong requirements.txt`
4. **Bước 4 — Đẩy nhánh của bạn lên GitHub/GitLab**:
   ```bash
   git push -u origin feature/what-if-simulator
   ```
5. **Bước 5 — Tạo Pull Request (PR) / Merge Request (MR)**:
   - Lên giao diện GitHub/GitLab bấm **"Create Pull Request"** từ nhánh `feature/what-if-simulator` vào nhánh `main` (hoặc `develop`).
   - Đồng đội/Tech Lead sẽ vào đọc code, nhận xét từng dòng (Code Review), và hệ thống tự động (CI/CD) sẽ chạy unit test.
6. **Bước 6 — Merge & Dọn dẹp nhánh**:
   - Khi PR được duyệt (Approved), bấm **Merge** (hoặc **Squash and Merge**) trên GitHub, xóa nhánh `feature/what-if-simulator` trên remote và kéo `main` mới về máy.

---

## PHẦN 3. 9 TÌNH HUỐNG THỰC TẾ HAY GẶP NHẤT & CÁCH "CỨU NGUY"

Đây là những tình huống mà 100% lập trình viên đều gặp phải trong thực tế.

---

### Tình huống 1: Đụng độ code (Merge Conflict) khi làm việc nhóm
**Khi nào xảy ra?**
Bạn và người bạn cùng nhóm cùng sửa **dòng thứ 25** của file `dss_engine.py`. Bạn kia push lên trước, khi bạn kéo code về (`git pull`) hoặc gộp nhánh (`git merge`), Git không biết nên giữ code của ai nên báo `CONFLICT`.

**Dấu hiệu trong file bị Conflict:**
```python
<<<<<<< HEAD (Current Change - Code trên máy bạn)
weights = [0.30, 0.20, 0.15, 0.15, 0.10, 0.10]
=======
weights = [0.28, 0.22, 0.16, 0.15, 0.10, 0.09]
>>>>>>> origin/main (Incoming Change - Code của đồng đội trên mạng)
```

**Cách xử lý nhanh nhất trên Antigravity IDE / VS Code:**
1. Mở file bị báo đỏ (`C` - Conflict). Ngay phía trên đoạn đụng độ, IDE sẽ hiện 4 nút bấm cực kỳ trực quan:
   - **Accept Current Change**: Giữ code của bạn, bỏ code của đồng đội.
   - **Accept Incoming Change**: Lấy code của đồng đội, bỏ code của bạn.
   - **Accept Both Changes**: Giữ cả hai đoạn code nối tiếp nhau.
   - **Compare Changes**: Mở bảng so sánh song song 2 bên.
   *(Hoặc bạn có thể tự sửa tay lại đoạn code cho đúng ý cả hai và xóa 3 dòng đánh dấu `<<<<<<<`, `=======`, `>>>>>>>`).*
2. Lưu file (`Ctrl + S`) $\to$ Bấm dấu **`+` (Stage Changes)** ở file đó $\to$ Bấm **Commit / Continue Merge**. Xong!

---

### Tình huống 2: Push bị từ chối (`! [rejected] main -> main (fetch first) / non-fast-forward`)
**Nguyên nhân:**
Trên GitHub đang có commit mới hơn mà máy bạn chưa có (do đồng đội vừa push lên, hoặc do bạn sửa file `README.md` trực tiếp trên web GitHub).

**Cách xử lý chuẩn:**
Kéo thay đổi mới trên mạng về và gắn commit của bạn lên trên cùng bằng `--rebase`, sau đó push lại:
```bash
git pull --rebase origin main
git push origin main
```
*(Nếu lúc `git pull --rebase` báo conflict, bạn giải quyết conflict như Tình huống 1 rồi gõ `git rebase --continue`, sau đó `git push`)*.

---

### Tình huống 3: Đang code dở dang thì phải chuyển gấp sang nhánh khác (hoặc kéo code mới về)
**Kịch bản:**
Bạn đang sửa dở 5 file ở nhánh `feature/ui`, code còn đang báo lỗi cú pháp chưa xong để commit, nhưng nhóm trưởng bảo: *"Chuyển gấp về nhánh `main` sửa lỗi tính điểm rồi demo cho thầy ngay!"*

**Cách xử lý bằng "Ngăn kéo tạm thời" (`git stash`) HOẶC "Commit tạm (WIP)":**

> **Câu hỏi thực tế:** *"Đang code dở 5 file ở nhánh `feature`, mình cứ commit và push nhánh `feature` đó lên GitHub rồi chuyển qua `main` được không?"*
> $\Rightarrow$ **HOÀN TOÀN ĐƯỢC!** Trong thực tế bạn có **2 cách** đều đúng, tùy tình huống mà chọn:

- **Cách A — Dùng `git stash` (Nhanh gọn khi không muốn tạo commit dở dang)**:
```bash
# 1. Cất tạm toàn bộ code đang sửa dở vào ngăn kéo bí mật (thư mục trở về sạch tinh)
git stash push -m "đang làm dở giao diện biểu đồ"

# 2. Thoải mái chuyển về main sửa lỗi và commit
git switch main
# ... sửa lỗi, commit, push ...

# 3. Quay lại nhánh cũ và lấy code trong ngăn kéo ra làm tiếp
git switch feature/ui
git stash pop
```

- **Cách B — Tạo "WIP Commit" (Commit tạm) trên nhánh `feature` rồi chuyển nhánh**:
  Vì nhánh `feature/ui` là nhánh của riêng bạn nên bạn hoàn toàn có thể lưu tạm thành 1 commit (thậm chí push lên GitHub để sao lưu), rồi chuyển về `main`:
```bash
# 1. Đang ở nhánh feature/ui -> lưu tạm thành commit WIP (Work In Progress)
git add -A
git commit -m "wip: đang làm dở 5 file giao diện"
git push origin feature/ui   # (Tùy chọn) đẩy lên GitHub cho chắc ăn

# 2. Chuyển sang main hoàn toàn sạch sẽ để làm việc khác
git switch main

# 3. Khi quay lại feature/ui làm tiếp:
git switch feature/ui
# Cách 3.1: Mở khóa lại commit tạm vừa rồi để code tiếp như chưa từng commit:
git reset --soft HEAD~1
# Hoặc Cách 3.2: Code xong xuôi rồi gộp đè vào commit WIP đó bằng:
git add -A && git commit --amend -m "feat: hoàn thiện giao diện biểu đồ"
```

---

### Tình huống 4: Lỡ gõ nhầm nội dung Commit hoặc quên thêm 1 file vào Commit vừa xong
**Kịch bản:**
Bạn vừa gõ `git commit -m "feat: hoàn thiện báo cáo"` xong thì phát hiện quên chưa lưu file `schema.sql` hoặc viết sai chính tả trong câu mô tả commit (và bạn **chưa push** lên mạng).

**Cách xử lý (Gộp đè vào commit ngay trước đó mà không tạo thêm commit rác):**
```bash
# 1. Thêm file bị thiếu vào Staging
git add backend/database/schema.sql

# 2. Gộp vào commit vừa rồi và sửa lại lời nhắn
git commit --amend -m "feat: hoàn thiện báo cáo và lược đồ CSDL"
```

---

### Tình huống 5: Lỡ ngồi code một hồi trên nhánh `main` mới nhớ ra quên tạo nhánh mới!
**Kịch bản:**
Theo quy định phải tạo nhánh `feature/ahp`, nhưng bạn quên mất cứ thế code thẳng trên `main` (chưa commit hoặc vừa commit ở local).

**Cách xử lý:**
- **Nếu bạn CHƯA commit** (chỉ đang sửa file):
  Chỉ cần tạo và chuyển sang nhánh mới, toàn bộ file đang sửa sẽ đi theo bạn sang nhánh mới luôn!
  ```bash
  git switch -c feature/ahp
  ```
- **Nếu bạn ĐÃ lỡ commit vào `main` ở máy** (nhưng chưa push):
  > **Bản chất tại sao phải `reset --hard`?**
  > Khi bạn lỡ `commit` vào `main` ở máy, nhánh `main` trên máy bạn (Local `main`) đã **tiến thêm 1 bước mới (Commit C)** so với nhánh `main` trên GitHub (`origin/main` vẫn đang ở **Commit B**).
  > Do đó:
  > 1. Ta gắn nhãn nhánh mới `feature/ahp` vào đúng vị trí **Commit C** đó để giữ lại toàn bộ code mới.
  > 2. Sau đó ta phải kéo nhánh `main` ở máy **lùi từ Commit C về lại Commit B (`origin/main`)** bằng lệnh `git reset --hard origin/main` để nhánh `main` ở máy trở lại sạch nguyên như trên GitHub!
  ```bash
  # 1. Tạo nhánh mới tại vị trí hiện tại (nhánh feature/ahp sẽ giữ Commit C vừa lỡ tạo)
  git branch feature/ahp
  # 2. Đưa nhánh main ở máy lùi lại về đúng vị trí của origin/main trên GitHub (Commit B)
  git reset --hard origin/main
  # 3. Chuyển sang nhánh feature/ahp (nơi đang giữ Commit C) để làm việc tiếp
  git switch feature/ahp
  ```

---

### Tình huống 6: Sửa code một hồi hỏng hết, muốn "Quay ngược thời gian" (Undo / Reset / Revert)
Tùy vào việc bạn muốn hủy ở mức độ nào, hãy chọn đúng công cụ:

| Mức độ muốn hủy | Lệnh thực hiện | Giải thích |
| :--- | :--- | :--- |
| **1. Hủy thay đổi ở 1 file chưa commit** (quay về lúc mới commit xong) | `git restore ten_file.py` *(hoặc bấm biểu tượng mũi tên quay ngược trên IDE)* | Xóa các dòng vừa gõ nhầm trong `ten_file.py`. |
| **2. Hủy lệnh `git add` (đưa file từ Staged về lại Working Directory)** | `git restore --staged ten_file.py` *(hoặc bấm dấu `-` trên IDE)* | Không mất chữ nào trong file, chỉ bỏ đánh dấu chuẩn bị commit. |
| **3. Hủy commit vừa tạo nhưng GIỮ NGUYÊN code đã gõ để sửa lại** | `git reset --soft HEAD~1` | Lùi lại 1 commit, toàn bộ code của commit đó vẫn nằm nguyên ở vùng Staged cho bạn sửa tiếp. **Rất an toàn!** |
| **4. Xóa sạch toàn bộ thay đổi để quay về đúng commit trước đó** | `git reset --hard HEAD~1` | **Cẩn thận:** Xóa cả commit lẫn code vừa gõ, đưa toàn bộ thư mục về trạng thái của commit trước. |
| **5. Hủy 1 commit ĐÃ PUSH lên GitHub khi làm việc nhóm** | `git revert <mã-commit>` | Tạo ra 1 commit mới có nội dung đảo ngược lại commit bị lỗi. Không làm thay đổi lịch sử của đồng đội. |

---

### Tình huống 7: Lỡ `git reset --hard` hoặc xóa nhầm nhánh làm mất sạch code — Cứu bằng `git reflog`!
**Đừng hoảng sợ!** Trong Git, một khi bạn đã từng `git commit`, dữ liệu hầu như không bao giờ mất ngay lập tức trong ít nhất 30–90 ngày. Git ghi lại mọi bước di chuyển của bạn trong **"Hộp đen" `reflog`**:

```bash
# 1. Mở hộp đen xem lịch sử mọi thao tác bạn đã làm
git reflog
```
Bạn sẽ thấy danh sách dạng:
```text
a1b2c3d (HEAD -> main) HEAD@{0}: reset: moving to HEAD~3
f9e8d7c HEAD@{1}: commit: feat: code xong toàn bộ giao diện React mất 5 tiếng
```
```bash
# 2. Khôi phục ngay lập tức về thời điểm trước khi bấm nhầm!
git reset --hard f9e8d7c
```
Toàn bộ 5 tiếng code của bạn sẽ sống lại nguyên vẹn 100%!

---

### Tình huống 8: Lỡ commit file mật khẩu (`.env`) hoặc thư mục nặng (`node_modules/`, `__pycache__/`)
Nếu bạn quên tạo `.gitignore` trước khi bấm `git add -A`, các file rác hoặc file mật khẩu sẽ bị đưa vào Git.
**Cách gỡ file ra khỏi Git nhưng KHÔNG xóa file đó trên ổ cứng của bạn:**
```bash
# 1. Thêm tên file/thư mục đó vào .gitignore trước
# 2. Xóa khỏi bộ nhớ theo dõi của Git (--cached nghĩa là giữ nguyên file trên ổ cứng)
git rm -r --cached __pycache__/
git rm --cached .env

# 3. Commit lại
git commit -m "chore: bỏ theo dõi file cache và .env"
git push
```

---

### Tình huống 9: Muốn lấy 1 thư mục từ máy khác về làm tiếp
- **Lần đầu tiên lấy dự án về máy mới**:
  ```bash
  git clone https://github.com/long6mui/Decision-Support-Systems.git
  ```
- **Những lần sau khi mở máy lên làm việc tiếp**:
  Luôn tập thói quen chạy `git pull` đầu tiên trước khi gõ code mới để lấy các cập nhật mới nhất về máy!

---

## PHẦN 4. QUẢN LÝ PHIÊN BẢN TRỰC TIẾP TRÊN ANTIGRAVITY IDE & VS CODE

Bạn hầu như **không cần nhớ lệnh Terminal** trong 90% công việc hàng ngày vì **Antigravity IDE** và **VS Code** đã tích hợp sẵn bộ công cụ quản lý Git cực mạnh.

### 4.1. Sử dụng Thanh Source Control (`Ctrl + Shift + G`)
Bấm tổ hợp phím **`Ctrl + Shift + G`** (hoặc biểu tượng nhánh cây ở thanh công cụ bên trái):

1. **Ý nghĩa thực sự của các ký hiệu `U`, `A`, `M`, `D` bên cạnh tên file**:
   > **QUY TẮC QUAN TRỌNG NHẤT:** Hễ một file còn xuất hiện chữ **`U`, `A`, `M`, hoặc `D`** trong tab **Source Control**, nghĩa là thay đổi đó **CHƯA ĐƯỢC COMMIT VÀ CHƯA ĐƯỢC PUSH LÊN GITHUB!** Nó mới chỉ nằm trên máy tính của bạn. Khi bạn Commit xong, danh sách này sẽ trống trơn.
   - **`U` (Untracked - Màu xanh lá)**: File bạn **mới tạo ra** trên máy, chưa từng được `git add` hay `git commit` lần nào.
   - **`A` (Index Added - Màu xanh lá)**: Khi một file mới tạo (`U`) được bạn bấm dấu **`+` (Stage Changes)** để đưa lên giỏ chuẩn bị Commit (**Staged Changes**), chữ **`U` sẽ biến thành chữ `A`** (báo hiệu: *"File mới này đã được đưa vào vùng Staged, sẵn sàng để Commit"*).
   - **`M` (Modified - Màu vàng cam)**: File này **trước đây đã có trong Git**, nhưng bạn **vừa sửa thêm nội dung trên máy** và **CHƯA commit / CHƯA push phần mới sửa đó lên Git**.
   - **`D` (Deleted - Màu đỏ gạch ngang)**: File này vốn đã có trong Git nhưng bạn vừa bấm xóa trên ổ cứng. Ở cây thư mục Explorer file đã biến mất, nhưng trong tab **Source Control** Git vẫn hiện tên file kèm chữ **`D`** để hỏi bạn: *"Bạn vừa xóa file này trên máy, bạn có muốn Commit việc xóa này lên Git không hay muốn khôi phục lại?"*.
     - *Tại sao khi xóa rồi bấm `Ctrl + Z` lại thấy `D` rồi chuyển sang `M`?* Khi bạn xóa file, Git ghi nhận trạng thái `D`. Khi bạn `Ctrl + Z` (hoặc sửa lại nội dung/dấu xuống dòng của file vừa hoàn tác), file sống lại trên ổ cứng nên không còn bị `D` nữa; nếu nội dung của nó có bất kỳ thay đổi nào so với bản commit cũ thì nó hiện `M` (còn nếu giống hệt 100% từng ký tự với bản commit cũ thì chữ `D` sẽ biến mất luôn).

2. **So sánh từng dòng code đã sửa (Visual Diff)**:
   - Bấm chuột trái vào bất kỳ file nào trong danh sách **Changes** $\to$ IDE sẽ mở cửa sổ chia đôi: **Bên trái (Màu đỏ)** là code cũ, **Bên phải (Màu xanh)** là code bạn vừa sửa.
   - Nhờ vậy trước khi commit, bạn luôn kiểm tra lại được mình có lỡ tay xóa nhầm dòng nào hay để sót lệnh `print()` debug nào không!

3. **Tuyệt kỹ: Chỉ Commit một vài dòng trong 1 file (Stage Selected Ranges)**:
   - Giả sử trong cùng 1 file `dss_engine.py`, bạn sửa cả thuật toán ở dòng 50 lẫn thêm ghi chú ở dòng 200.
   - Trong màn hình Diff, bôi đen các dòng ở đoạn 50 $\to$ Chuột phải chọn **"Stage Selected Ranges"**. Chỉ đúng những dòng đó được đưa vào Commit!

4. **Commit & Push chỉ bằng 1 nút bấm**:
   - Di chuột vào mục **Changes**, bấm dấu **`+` (Stage All Changes)** để đưa các file lên mục **Staged Changes**.
   - Nhập nội dung mô tả vào ô **Message** phía trên.
   - Bấm nút **Commit** (hoặc bấm mũi tên nhỏ cạnh nút Commit chọn **Commit & Push** / **Commit & Sync** để vừa lưu vừa đẩy thẳng lên GitHub).

---

### 4.2. Quản lý Nhánh & Xem Lịch sử Thời gian (Timeline) ngay trên Giao diện
1. **Chuyển nhánh / Tạo nhánh mới trong 2 giây**:
   - Nhìn xuống **góc dưới cùng bên trái** của thanh trạng thái (Status Bar), bạn sẽ thấy biểu tượng nhánh kèm chữ `main`.
   - Bấm vào chữ `main` đó $\to$ Một bảng chọn hiện ra ở giữa màn hình cho phép bạn:
     - **Create new branch...**: Tạo nhánh mới ngay lập tức.
     - Hoặc chọn 1 nhánh có sẵn để chuyển sang nhánh đó.
2. **Xem lịch sử biến đổi của riêng 1 file (Timeline View)**:
   - Ở tab **Explorer (`Ctrl + Shift + E`)**, khi bạn đang mở bất kỳ file nào (ví dụ `README.md`), hãy nhìn xuống mục **TIMELINE** ở góc dưới bên trái.
   - Nó liệt kê toàn bộ các lần lưu và các Commit từng chạm vào file đó. Bấm vào bất kỳ mốc thời gian nào để xem file đó trông như thế nào trong quá khứ!

---

### 4.3. Kết hợp Sức mạnh AI trên Antigravity IDE để Quản lý Git
Vì bạn đang sử dụng **Antigravity IDE**, bạn có những lợi thế vượt trội hơn hẳn cách dùng Git truyền thống:
1. **Nhờ AI kiểm tra và đẩy code tự động bằng ngôn ngữ tự nhiên**:
   - Bạn chỉ cần nhắn trong khung Chat giống như bạn vừa làm:
     - *"Kiểm tra xem mình vừa sửa những gì, tạo commit theo chuẩn Conventional Commits và push lên nhánh `main` giúp mình."*
     - *"Tạo giúp mình nhánh mới `feature/them-tieu-chi-c7` và chuyển sang nhánh đó."*
     - *"Mình vừa sửa hỏng file `dss_engine.py`, khôi phục lại file này về bản commit gần nhất giúp mình."*
2. **Nhờ AI giải quyết Merge Conflict phức tạp**:
   - Khi gặp conflict khó mà bạn không chắc nên giữ logic nào, bạn chỉ cần nhắn Antigravity: *"Giải quyết merge conflict trong file `dss_engine.py` sao cho giữ được cả tính năng What-If mới của mình lẫn phần tối ưu tốc độ của đồng đội."* AI sẽ đọc hiểu ngữ nghĩa cả hai đoạn code và hợp nhất chính xác cho bạn!

---

### 4.4. Hai Extension (Tiện ích mở rộng) Nên Cài Thêm
Mở tab **Extensions (`Ctrl + Shift + X`)** trên Antigravity IDE / VS Code và tìm cài 2 tiện ích miễn phí nổi tiếng nhất cho Git:
1. **Git Graph** (của `mhutchie`): Vẽ sơ đồ đường tàu điện ngầm của toàn bộ các nhánh và commit cực đẹp; chuột phải vào bất kỳ nút tròn nào trên đồ thị để Reset, Revert, Merge, tạo nhánh, gắn Tag mà không cần gõ 1 chữ lệnh nào.
2. **GitLens** (của `GitKraken`): Khi bạn đặt con trỏ chuột vào bất kỳ dòng code nào, nó sẽ hiện dòng chữ mờ nhỏ bên cạnh cho biết: *"Ai là người viết dòng code này, viết vào ngày giờ nào, thuộc commit nào"*.

---

## PHẦN 5. BẢNG TRA CỨU NHANH (CHEAT SHEET) CÁC LỆNH QUAN TRỌNG NHẤT

```bash
# --- 1. KHỞI TẠO & CẤU HÌNH ---
git init                                  # Biến thư mục hiện tại thành kho Git
git clone <url>                           # Tải dự án từ GitHub về máy
git config --global user.name "Tên Bạn"   # Đặt tên hiển thị trong lịch sử commit
git config --global user.email "email"    # Đặt email liên kết tài khoản GitHub

# --- 2. THAO TÁC HÀNG NGÀY ---
git status                                # Kiểm tra những file nào đang thay đổi
git add <tên-file>                        # Đưa 1 file vào vùng chuẩn bị (Staging)
git add -A                                # Đưa toàn bộ thay đổi vào vùng chuẩn bị
git commit -m "feat: nội dung"            # Lưu bản chụp (snapshot) vào kho máy tính
git pull origin main                      # Kéo code mới nhất từ GitHub về máy
git push origin main                      # Đẩy các commit mới từ máy lên GitHub

# --- 3. LÀM VIỆC VỚI NHÁNH (BRANCH) ---
git branch                                # Xem danh sách các nhánh trên máy
git switch -c <tên-nhánh-mới>             # Tạo nhánh mới và chuyển sang nhánh đó luôn
git switch <tên-nhánh>                    # Chuyển sang nhánh khác
git merge <tên-nhánh-phụ>                 # Gộp code từ nhánh phụ vào nhánh đang đứng
git branch -d <tên-nhánh>                 # Xóa nhánh sau khi đã gộp xong

# --- 4. CỨU NGUY & LỊCH SỬ ---
git log --oneline --graph --all           # Xem sơ đồ lịch sử commit gọn đẹp
git stash                                 # Cất tạm code đang sửa dở vào ngăn kéo
git stash pop                             # Lấy lại code từ ngăn kéo ra làm tiếp
git restore <tên-file>                    # Bỏ các chỉnh sửa chưa commit ở 1 file
git reset --soft HEAD~1                   # Hủy commit vừa tạo nhưng giữ nguyên code đã gõ
git reflog                                # Xem "hộp đen" để khôi phục mọi commit bị mất
```

---

## PHẦN 6. CƠ CHẾ PHÂN QUYỀN TRONG PROJECT PUBLIC & QUY TRÌNH ĐÓNG GÓP CODE

Rất nhiều người khi mới để Repository ở chế độ **Public** thường lo lắng: *"Để Public thế này thì người lạ trên mạng có vào sửa bậy, xóa code hay push nhánh rác lên dự án của mình được không?"*

> **Câu trả lời ngắn gọn:** **KHÔNG BAO GIỜ!**
> Chế độ **Public** chỉ có nghĩa là **"Ai cũng được XEM và TẢI VỀ (`clone` / `pull`)"**, còn quyền **GHI (`push`, tạo nhánh, xóa nhánh, gộp code)** bị khóa chặt, chỉ dành cho một mình bạn (hoặc người được bạn đích thân gửi lời mời).

---

### 6.1. Hai luồng làm việc khi Project của bạn là Public

Tùy vào việc người muốn sửa code là **Người lạ ngoài cộng đồng** hay **Bạn cùng nhóm đồ án**, quy trình sẽ hoàn toàn khác nhau:

```mermaid
flowchart TB
    subgraph L1["Luồng 1: Người ngoài (Không có quyền Write trên Repo của bạn)"]
        A1["Thấy Repo Public của bạn"] --> A2["Bấm nút FORK<br/>(Tạo bản sao về tài khoản của họ)"]
        A2 --> A3["Clone bản Fork về máy họ,<br/>tạo branch, commit & push lên Repo của họ"]
        A3 --> A4["Bấm New Pull Request (PR)<br/>gửi yêu cầu xin gộp code sang Repo của bạn"]
        A4 --> A5{"Bạn (Chủ Repo)<br/>Kiểm tra & Quyết định"}
        A5 -- "Đồng ý" --> A6["Bấm Merge vào main"]
        A5 -- "Từ chối" --> A7["Bấm Close PR"]
    end

    subgraph L2["Luồng 2: Bạn cùng nhóm (Được bạn mời làm Collaborator)"]
        B1["Bạn vào Settings -> Collaborators<br/>-> Add people mời bạn cùng nhóm"] --> B2["Bạn cùng nhóm Clone trực tiếp<br/>Repo của bạn về máy"]
        B2 --> B3["Tạo nhánh mới (git switch -c feature/x)<br/>và Push thẳng nhánh đó lên Repo của bạn"]
        B3 --> B4["Tạo Pull Request ngay trong Repo<br/>để cả nhóm review rồi Merge vào main"]
    end
```

#### Trường hợp A: Người lạ trên mạng muốn sửa/đóng góp vào Project Public của bạn (Fork & Pull Request)
1. **Họ thử `git push` thẳng vào repo của bạn được không?**
   - Không! Nếu họ `git clone https://github.com/long6mui/Decision-Support-Systems.git` về máy, sửa code rồi gõ `git push`, GitHub sẽ chặn ngay lập tức với lỗi:
     `remote: Permission to long6mui/Decision-Support-Systems.git denied to nguoi-la. (403 Forbidden)`
2. **Cách duy nhất để người ngoài đóng góp code (Chuẩn Open Source toàn cầu)**:
   - **Bước 1 (Fork)**: Họ bấm nút **Fork** ở góc trên bên phải trang GitHub của bạn. GitHub sẽ tạo một bản copy 100% sang tài khoản của họ (`github.com/nguoi-la/Decision-Support-Systems`).
   - **Bước 2 (Branch & Push trên nhà của họ)**: Trên bản Fork đó, họ là chủ nên họ thoải mái tạo nhánh `fix/loi-chinh-ta`, sửa code và `push` lên bản Fork của họ.
   - **Bước 3 (Mở Pull Request sang nhà bạn)**: Họ bấm **"Contribute" $\to$ "Open Pull Request"** gửi sang nhánh `main` của bạn kèm lời nhắn giải thích.
   - **Bước 4 (Bạn duyệt)**: Bạn nhận được thông báo, vào tab **Pull Requests** xem từng dòng họ sửa (màu xanh/đỏ). Nếu ưng ý, bạn bấm **Merge pull request**; nếu không thích, bạn bấm **Close** — họ không thể tự ý làm gì ảnh hưởng đến code của bạn.

#### Trường hợp B: Bạn làm đồ án nhóm với 2–5 người bạn (Collaborators)
Khi làm chung một nhóm, bạn muốn các thành viên trong nhóm có thể tự tạo branch và `push` nhánh của họ lên chung 1 repo:
1. Bạn vào trang GitHub của dự án $\to$ chọn tab **`Settings`** (bánh răng) $\to$ mục **`Collaborators`** ở menu trái $\to$ bấm **`Add people`**.
2. Nhập tên tài khoản GitHub (hoặc email) của các bạn trong nhóm.
3. Khi bạn của bạn bấm **Accept Invitation** trong email, họ chính thức có quyền **Write (Ghi)** trên repo đó!
4. Từ lúc này, các thành viên trong nhóm chỉ cần:
   - `git clone` chung 1 đường link repo của bạn.
   - Mỗi người tự tạo nhánh riêng (`git switch -c feature/phan-cua-huy`) và `git push -u origin feature/phan-cua-huy` trực tiếp lên repo.

---

### 6.2. Bảng Phân tích Các Cấp Quyền (Permissions) trên GitHub

#### 1. Đối với Tài khoản Cá nhân (Personal Repository)
| Vai trò | Quyền `Clone / Pull` | Quyền Tạo Branch & `Push` trực tiếp | Quyền Duyệt (Merge) Pull Request | Quyền Xóa Repo / Đổi Cài đặt Bảo mật |
| :--- | :---: | :---: | :---: | :---: |
| **Người xem bất kỳ (Public Viewer)** | ✅ Có | ❌ Không (Phải dùng **Fork**) | ❌ Không | ❌ Không |
| **Cộng sự được mời (Collaborator)** | ✅ Có | ✅ Có | ✅ Có | ❌ Không |
| **Chủ sở hữu (Owner - Bạn)** | ✅ Có | ✅ Có | ✅ Có | ✅ Toàn quyền |

#### 2. Đối với Tài khoản Công ty / Tổ chức (GitHub Organization)
Khi đi làm tại doanh nghiệp, công ty không dùng tài khoản cá nhân mà dùng **GitHub Organization** với **5 cấp độ phân quyền** chi tiết:
1. **`Read` (Chỉ đọc)**: Dành cho thành viên bên ngoài bộ phận hoặc thực tập sinh mới vào tìm hiểu — chỉ được xem và `clone`/`pull`.
2. **`Triage` (Điều phối)**: Được quyền quản lý báo lỗi (Issues), gắn nhãn (Labels), phân loại Pull Request nhưng **không** được `push` hay `merge` code.
3. **`Write` (Lập trình viên - Developer)**: Quyền tiêu chuẩn của kỹ sư phần mềm — được `pull`, tạo branch mới, `push` vào các nhánh tính năng (`feature/*`), mở Pull Request.
4. **`Maintain` (Trưởng nhóm kỹ thuật - Tech Lead / PM)**: Có toàn bộ quyền `Write` + quyền cấu hình khóa bảo vệ nhánh (`Branch Protection`), duyệt và gộp code vào nhánh `main`/`release`, nhưng không được xóa kho chứa của công ty.
5. **`Admin` (Quản trị tối cao - CTO / Owner)**: Toàn quyền thêm/xóa nhân sự, cài đặt bảo mật và xóa dự án.

---

### 6.3. Cách "Khóa bảo vệ nhánh `main`" để Đồng đội không lỡ tay Push thẳng vào `main`

Khi bạn đã mời 3 người bạn vào làm **Collaborator**, cả 3 người đều có quyền `push`. Để tránh việc một bạn trong nhóm quên tạo nhánh mới mà gõ `git push origin main` (hoặc tệ hơn là `git push --force`) làm đè mất code của cả nhóm, các dự án thực tế luôn bật **Branch Protection Rule** cho nhánh `main`:

**Cách bật trên GitHub (chỉ mất 30 giây):**
1. Vào Repo của bạn trên GitHub $\to$ **`Settings`** $\to$ mục **`Branches`** (hoặc **`Rules` $\to$ `Rulesets`** ở menu bên trái).
2. Bấm **`Add branch protection rule`** (hoặc **`New branch ruleset`**).
3. Ở ô **Branch name pattern**, gõ: `main`
4. Tích chọn các ô bảo vệ quan trọng sau:
   - ☑️ **`Require a pull request before merging`**: Bắt buộc mọi thành viên muốn đưa code vào `main` phải tạo nhánh riêng rồi mở Pull Request; nếu ai cố tình `git push origin main` trực tiếp từ máy tính sẽ bị chặn lại.
   - ☑️ **`Require approvals`**: Bắt buộc phải có ít nhất 1 thành viên khác (hoặc nhóm trưởng) bấm **Approve (Duyệt)** trên Pull Request thì nút Merge mới sáng lên.
   - ☑️ **`Do not allow bypassing the above settings`** *(Tùy chọn)*: Áp dụng quy tắc này cho cả chính bạn (Admin) để tránh tự mình bấm nhầm.
5. Bấm **Create / Save changes**.

