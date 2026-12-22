# Phân tích và thiết kế: bảng xếp hạng shop

## 1. Input / Output

| Phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `add` | `code: str`, `rating: int \| float` | `"Đã thêm <MA>: <rating> sao"`, chèn đúng vị trí vào `_rows` | Mã khác kiểu được chuẩn hoá (Bẫy 1); mã sai → `"Mã không hợp lệ: <MA>"`; điểm ngoài `[0, 5]` hoặc `bool` → `"Điểm không hợp lệ: <rating>"` (Bẫy 3); trùng mã → `"Shop đã có: <MA>"` |
| `update` | `code: str`, `rating: int \| float` | `"Đã cập nhật <MA>: <old> -> <new> sao"`, xoá vị trí cũ và chèn đúng vị trí mới | Kiểm tra điểm **trước**: điểm ngoài `[0, 5]` → `"Điểm không hợp lệ: <rating>"` (Bẫy 3); không tồn tại → `"Không có shop <MA>"`; không bị lặp shop, số shop không đổi (Bẫy 4) |
| `top` | `k: int` | `list[str]` gồm `k` dòng dạng `"1. SL102 4.9 sao"` | `k <= 0` hoặc bảng rỗng → `[]`; `k > n` → trả toàn bộ bảng |
| `rank_of` | `code: str` | `"<MA> đứng thứ <hạng>/<n>"` (chuẩn hoá mã trước khi tra) | Chưa có shop → `"Không có shop <MA>"` |

## 2. Thiết kế dữ liệu và hàm so sánh

- **Cấu trúc lưu trữ:**
  - `self._rows`: `list` các cặp `[code, rating]` **luôn giữ đúng thứ tự xếp hạng** (không dùng `sort()`, `sorted()`, `insert()`).
  - `self._ratings`: `dict` ánh xạ `code -> rating` để kiểm tra `"shop đã có"` và lấy điểm cũ trong **`O(1)` trung bình**.
- **Quy tắc so sánh "`a` đứng trước `b`" (`_comes_before(a, b)`):**
  - Bằng lời: shop có điểm cao hơn đứng trước; nếu hai shop cùng điểm thì shop có mã chuỗi nhỏ hơn (theo thứ tự từ điển ASCII) đứng trước.
  - Mã giả:
    ```text
    function comes_before(a, b):
        if a.rating != b.rating:
            return a.rating > b.rating
        return a.code < b.code
    ```

## 3. Giải thuật update từng bước và lưu đồ

- **Các bước:**
  - **B1:** Kiểm tra `rating` có phải số thực/nguyên (loại `bool`) trong `[0, 5]`. Sai → trả `"Điểm không hợp lệ: <rating>"`, dừng.
  - **B2:** Chuẩn hoá `norm = normalize(code)`.
  - **B3:** Tra `norm` trong `_ratings` (`O(1)`). Không có → trả `"Không có shop <norm>"`, dừng.
  - **B4:** Lưu `old_rating = _ratings[norm]`.
  - **B5:** Gỡ shop `norm` khỏi `_rows` (`_remove_by_code`).
  - **B6:** Cập nhật `_ratings[norm] = rating` và chèn `[norm, rating]` vào đúng vị trí trong `_rows` bằng lượt dịch của Insertion sort (`_insert_sorted`).
  - **B7:** Trả `"Đã cập nhật <norm>: <old_rating> -> <rating> sao"`.
- **Vì sao phải bỏ shop khỏi bảng trước khi chèn lại?** Nếu chèn trực tiếp bản mới mà chưa gỡ bản cũ, cùng một shop sẽ xuất hiện **hai lần** trong bảng xếp hạng, làm sai `len(_rows)` và đẩy sai hạng toàn bộ các shop phía sau.

```mermaid
flowchart TD
    S["Bắt đầu update(code, rating)"] --> V{"rating hợp lệ 0..5?"}
    V -- "Không" --> E1["Trả 'Điểm không hợp lệ'"]
    V -- "Có" --> N["norm = normalize(code)"]
    N --> F{"norm có trong _ratings?"}
    F -- "Không" --> E2["Trả 'Không có shop'"]
    F -- "Có" --> O["Lưu old_rating, xoá norm khỏi _rows"]
    O --> I["Cập nhật _ratings & chèn [norm, rating] vào _rows"]
    I --> R["Trả 'Đã cập nhật ...'"]
```

## 4. Chạy tay bảy lệnh add

| Lệnh | Thông báo | Bảng sau lệnh |
|---|---|---|
| `add("SL101", 4.6)` | `Đã thêm SL101: 4.6 sao` | `[SL101: 4.6]` |
| `add("SL102", 4.9)` | `Đã thêm SL102: 4.9 sao` | `[SL102: 4.9, SL101: 4.6]` |
| `add(" sl103 ", 4.6)` | `Đã thêm SL103: 4.6 sao` | `[SL102: 4.9, SL101: 4.6, SL103: 4.6]` |
| `add("SL1A4", 4.0)` | `Mã không hợp lệ: SL1A4` | Không đổi |
| `add("SL104", 5.3)` | `Điểm không hợp lệ: 5.3` | Không đổi |
| `add("SL101", 3.0)` | `Shop đã có: SL101` | Không đổi |
| `add("SL105", 3.8)` | `Đã thêm SL105: 3.8 sao` | `[SL102: 4.9, SL101: 4.6, SL103: 4.6, SL105: 3.8]` |

## 5. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `add(" sl101 ", 3.0)` khi đã có `SL101` (Bẫy 1) | `"Shop đã có: SL101"` | `"Shop đã có: SL101"` |
| `add("SL10", 4.0)`, `add("SL1A4", 4.0)` (Bẫy 1) | `"Mã không hợp lệ: SL10"`, `"Mã không hợp lệ: SL1A4"` | Đúng cả hai |
| `add("SL109", 4.6), ("SL101", 4.6), ("SL105", 4.6)` (Bẫy 2) | `SL101`, `SL105`, `SL109` | `["1. SL101 4.6 sao", "2. SL105 4.6 sao", "3. SL109 4.6 sao"]` |
| `add("SL105", -1)`, `update("SL101", 7)` (Bẫy 3) | `"Điểm không hợp lệ: -1"`, `"Điểm không hợp lệ: 7"` | Đúng cả hai, bảng không đổi |
| `update("SL103", 5.0)` từ cuối lên đầu (Bẫy 4) | `"SL103 đứng thứ 1/3"`, không lặp | `"SL103 đứng thứ 1/3"`, tổng `3` shop |
| `1.000` shop + `2.000` lần `update` ngẫu nhiên (Bẫy 5) | `< 3 giây`, top 5 đúng thứ tự | Đạt (`test_2000_shop_va_2000_cap_nhat` pass) |

## 6. Độ phức tạp

| Phương thức | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `add` | `O(n)` (tra trùng `O(1)` qua `_ratings`, dời chèn `O(n)` trên `_rows`) | `O(1)` mỗi lần thêm (`O(n)` cho cả bảng) |
| `update` | `O(n)` (tra `_ratings` `O(1)`, gỡ + chèn một lượt Insertion sort `O(n)`) | `O(1)` |
| `top(k)` | `O(min(k, n))` (lấy thẳng `k` phần tử đầu của bảng đã xếp) | `O(min(k, n))` (tạo list kết quả) |
| `rank_of` | `O(n)` (kiểm tra tồn tại `O(1)`, quét tìm chỉ số trên `_rows` `O(n)`) | `O(1)` |

**So sánh với xếp lại cả bảng bằng Insertion sort sau mỗi lần cập nhật:**
- Cách xếp lại cả bảng tốn **`O(n²)`** mỗi lần `update` → `2.000` lần cập nhật trên `1.000` shop sẽ chậm hơn gấp hàng trăm lần.
- Cách giữ bảng luôn đã xếp chỉ tốn **`O(n)`** mỗi lần `add`/`update`, và `top(k)` gần như tức thì (`O(k)`).
