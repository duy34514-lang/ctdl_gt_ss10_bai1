# Phân tích và thiết kế: hàng chờ ưu tiên khách TikiNOW

# 1. Input / Output

| Hàm / phương thức | Đầu vào | Trả về khi hợp lệ | Trả về trong các bẫy |
| --- | --- | --- | --- |
| `add(code, is_vip=False)` | `code` (mã khách), `is_vip` (`bool`, mặc định `False`) | Thêm `code` vào cuối `self.vip` (nếu `is_vip`) hoặc `self.normal`, ghi nhận vào `self._in_queue`, trả về `True` | `code` đã tồn tại trong **một trong hai hàng** (kể cả thêm trùng ở hàng còn lại) → không thêm, trả về `False`; sau khi khách đã được `serve()` thì có thể `add` lại (`True`) |
| `serve()` | Không có | Lấy và xóa khách đầu hàng được chọn theo quy tắc ưu tiên (tối đa `VIP_STREAK = 3` khách VIP liên tiếp nếu có khách thường chờ), trả về mã khách | Cả hai hàng đều rỗng → trả về `None`; hàng thường rỗng → phục vụ liên tiếp toàn bộ VIP; đã phục vụ $\ge 3$ VIP liên tiếp khi hàng thường rỗng rồi khách thường mới đến → phục vụ ngay khách thường ở lượt kế tiếp |
| `waiting()` | Không có | Trả về bộ `(len(self.vip), len(self.normal))` | Cả hai hàng rỗng → `(0, 0)` |
| `serve_all(desk)` | `desk` (`PriorityDesk`) | Trả về `list` mã khách theo đúng thứ tự được phục vụ cho tới khi cả hai hàng rỗng | `desk` rỗng → trả về `[]` |

# 2. Thông tin lưu thêm; bảng điều kiện chọn hàng

Ngoài hai hàng chờ `self.vip` và `self.normal`, `PriorityDesk` lưu thêm hai biến trạng thái:
- `self._vip_streak` (`int`, khởi tạo `0`): đếm số khách VIP đã được phục vụ liên tiếp kể từ lần phục vụ khách thường gần nhất (hoặc từ lúc khởi tạo).
- `self._in_queue` (`set`): tập các mã khách hiện đang nằm trong một trong hai hàng chờ, giúp kiểm tra trùng lặp trong $O(1)$ thay vì duyệt tuyến tính `deque`.

Điều kiện chọn hàng trong `serve()` dùng `self._vip_streak < VIP_STREAK` (không dùng `!= VIP_STREAK`), đảm bảo dù `self._vip_streak` vượt quá `3` khi hàng thường rỗng thì ngay khi khách thường mới xuất hiện vẫn được phục vụ ngay:

| VIP đang chờ | Thường đang chờ | Số VIP liên tiếp | Phục vụ |
| --- | --- | --- | --- |
| Không (`len == 0`) | Không (`len == 0`) | Bất kỳ | Trả về `None` |
| Không (`len == 0`) | Có (`len > 0`) | Bất kỳ | Khách đầu hàng **thường**; đặt `_vip_streak = 0` |
| Có (`len > 0`) | Không (`len == 0`) | Bất kỳ ($0, 1, 2, 3, \dots$) | Khách đầu hàng **VIP**; tăng `_vip_streak += 1` |
| Có (`len > 0`) | Có (`len > 0`) | `< 3` ($0, 1, 2$) | Khách đầu hàng **VIP**; tăng `_vip_streak += 1` |
| Có (`len > 0`) | Có (`len > 0`) | $\ge 3$ ($3, 4, \dots$) | Khách đầu hàng **thường**; đặt `_vip_streak = 0` |

# 3. Chạy tay ví dụ và bẫy 3

**Ví dụ mẫu** (`normal = [T1, T2]`, `vip = [V1, V2, V3, V4, V5]`, ban đầu `_vip_streak = 0`):

| Lượt | Hàng VIP (trước lượt) | Hàng thường (trước lượt) | Số VIP liên tiếp | Phục vụ |
| --- | --- | --- | --- | --- |
| 1 | `[V1, V2, V3, V4, V5]` | `[T1, T2]` | `0 → 1` | `V1` |
| 2 | `[V2, V3, V4, V5]` | `[T1, T2]` | `1 → 2` | `V2` |
| 3 | `[V3, V4, V5]` | `[T1, T2]` | `2 → 3` | `V3` |
| 4 | `[V4, V5]` | `[T1, T2]` | `3 → 0` | `T1` (đã đủ 3 VIP liên tiếp và có thường chờ) |
| 5 | `[V4, V5]` | `[T2]` | `0 → 1` | `V4` |
| 6 | `[V5]` | `[T2]` | `1 → 2` | `V5` |
| 7 | `[]` | `[T2]` | `2 → 0` | `T2` |

Kết quả: `['V1', 'V2', 'V3', 'T1', 'V4', 'V5', 'T2']`.

**Bẫy 3** (`4` khách VIP `V1..V4` được phục vụ khi hàng thường rỗng, sau đó `V5` (VIP) và `T1` (thường) mới vào hàng):

| Lượt | Hàng VIP (trước lượt) | Hàng thường (trước lượt) | Số VIP liên tiếp | Phục vụ |
| --- | --- | --- | --- | --- |
| 1–4 | `[V1, V2, V3, V4]` → `[]` | `[]` | `0 → 1 → 2 → 3 → 4` | Lần lượt `V1`, `V2`, `V3`, `V4` |
| Sau khi thêm `V5`, `T1` | `[V5]` | `[T1]` | `4` | Chưa phục vụ |
| 5 | `[V5]` | `[T1]` | `4 → 0` | **`T1`** (vì `_vip_streak = 4 >= 3` và có `T1` chờ) |
| 6 | `[V5]` | `[]` | `0 → 1` | `V5` |

Nếu cài nhầm thành `_vip_streak != 3` thì ở lượt 5 với `_vip_streak = 4`, hệ thống sẽ phục vụ tiếp `V5` làm `T1` bị bỏ quên vô hạn nếu VIP tiếp tục đến. Nhờ dùng `_vip_streak < VIP_STREAK` (tức chọn thường khi `_vip_streak >= 3`), bẫy 3 được xử lý triệt để.

# 4. Vì sao dùng deque

- Hàng chờ tuân theo nguyên tắc **FIFO** (vào cuối, ra đầu). Nếu dùng `list` Python rồi gọi `list.pop(0)` khi phục vụ ở đầu hàng, Python phải dịch trái toàn bộ $n - 1$ phần tử còn lại nên mỗi lượt `serve()` tốn $O(n)$, khiến `serve_all` cho $n$ khách mất $O(n^2)$.
- `collections.deque` được cài đặt bằng danh sách liên kết các khối mảng hai đầu, nên `append()` (vào cuối) và `popleft()` (lấy đầu) đều đạt **$O(1)$**, giúp xử lý `100.000` khách chỉ trong vài phần mười giây.

# 5. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Kết quả chạy thật |
| --- | --- | --- |
| Mẫu `__main__`: `T1, T2` + `V1..V5`, thêm trùng `V2` | `add("V2")` trả `False`, `waiting() == (5, 2)`, phục vụ `['V1', 'V2', 'V3', 'T1', 'V4', 'V5', 'T2']` | Khớp hoàn toàn khi chạy `python cskh_uu_tien.py` và `test_vi_du_uu_tien_va_chong_bo_quen` |
| Chỉ có VIP (`V0..V4`) / chỉ có thường (`T1..T3`) | Phục vụ đúng thứ tự FIFO từng hàng | `test_chi_co_vip`, `test_chi_co_khach_thuong` ĐẠT |
| Bẫy 3: `V1..V4` phục vụ khi thường rỗng, sau đó thêm `V5` và `T1` | Lượt kế tiếp phục vụ `T1` trước `V5` | `test_bay_3_vip_lien_tiep_khi_thuong_rong_roi_thuong_den` ĐẠT |
| Thêm trùng cùng hàng & khác hàng; hàng rỗng | Trùng trả `False` (cho phép thêm lại sau khi `serve()`); rỗng `serve() is None` | `test_them_trung_cung_hang_va_khac_hang`, `test_hang_rong_va_waiting` ĐẠT |
| `100.000` khách (`50.000` VIP + `50.000` thường) | Phục vụ đủ `100.000` lượt `< 2s`, `waiting() == (0, 0)` | `test_hieu_nang_100000_khach` ĐẠT (cả 7 test `pytest` chạy trong `0.43s`) |

# 6. Độ phức tạp

Gọi $n$ là tổng số khách đang chờ (hoặc tổng số khách đưa qua hệ thống trong `serve_all`):

| Thao tác | Thời gian | Bộ nhớ phụ | Ghi chú |
| --- | --- | --- | --- |
| `add(code, is_vip)` | $O(1)$ trung bình | $O(1)$ | Tra cứu/thêm vào `set` `_in_queue` và `deque.append` đều $O(1)$ |
| `serve()` | $O(1)$ trung bình | $O(1)$ | `deque.popleft()` và `set.remove()` đều $O(1)$ |
| `waiting()` | $O(1)$ | $O(1)$ | Chỉ đọc `len(self.vip)` và `len(self.normal)` |
| `serve_all(desk)` | $O(n)$ | $O(n)$ | Gọi $n$ lần `serve()` ($O(1)$ mỗi lần) và lưu danh sách kết quả gồm $n$ mã |
