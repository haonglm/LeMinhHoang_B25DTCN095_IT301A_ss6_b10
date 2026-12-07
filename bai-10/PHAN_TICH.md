# Phân tích và thiết kế: hàng chờ đơn ở bếp trung tâm

## 1. Input / Output

| Thao tác | Đầu vào | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `KitchenQueue(capacity)` | `capacity` (`int` dương) | Khởi tạo vùng lưu trữ cố định `[None] * capacity` và các con trỏ/bộ đếm | `capacity` không phải `int` (như `2.5`, `"3"`, `True`) hoặc `capacity < 1` -> báo `ValueError("Sức chứa phải là số nguyên dương")` |
| `enqueue(code)` | `code` (mã đơn bất kỳ) | Ghi vào ô cuối hàng, cập nhật con trỏ, trả `True` | Hàng đã đầy -> trả `False`, giữ nguyên vùng lưu trữ và thứ tự hàng |
| `dequeue()` | Không có | Lấy mã đơn đầu hàng, gán ô đó thành `None`, dời con trỏ đầu hàng, trả mã đơn | Hàng rỗng -> trả `None` |
| `peek()`, `size()`, `is_full()`, `to_list()` | Không có | `peek()` trả đơn đầu (không xóa); `size()` trả `int` số đơn chờ; `is_full()` trả `bool`; `to_list()` trả `list` từ đầu tới cuối hàng | Hàng rỗng: `peek()` trả `None`, `size()` trả `0`, `is_full()` trả `False`, `to_list()` trả `[]`; sau khi lấy hết: mọi ô trong `_data` là `None` |

## 2. Thông tin cần lưu thêm; vùng lưu trữ qua từng bước của bẫy 2

Ngoài `_data = [None] * capacity` và `_capacity = capacity`, cần lưu thêm 3 biến:
- `_head = 0`: chỉ số ô chứa đơn đứng đầu hàng hiện tại.
- `_tail = 0`: chỉ số ô kế tiếp sẽ ghi đơn mới vào cuối hàng.
- `_size = 0`: số đơn đang chờ trong hàng (giúp phân biệt rỗng/đầy dễ dàng và trả `size()`, `is_full()` trong `O(1)`).

Vùng lưu trữ 3 ô (`capacity = 3`) qua từng bước của bẫy 2 (thêm `A`, `B`, `C` -> lấy 2 đơn -> thêm `D`, `E`):

| Bước | _data | Đầu hàng | Số đơn |
|---|---|---|---|
| Khởi tạo | `[None, None, None]` | `_head = 0` (`_tail = 0`) | `0` |
| Thêm `A` | `['A', None, None]` | `_head = 0` (`_tail = 1`) | `1` |
| Thêm `B` | `['A', 'B', None]` | `_head = 0` (`_tail = 2`) | `2` |
| Thêm `C` (đầy) | `['A', 'B', 'C']` | `_head = 0` (`_tail = 0`) | `3` |
| Lấy đơn (`A`) | `[None, 'B', 'C']` | `_head = 1` (`_tail = 0`) | `2` |
| Lấy đơn (`B`) | `[None, None, 'C']` | `_head = 2` (`_tail = 0`) | `1` |
| Thêm `D` | `['D', None, 'C']` | `_head = 2` (`_tail = 1`), hàng: `['C', 'D']` | `2` |
| Thêm `E` | `['D', 'E', 'C']` | `_head = 2` (`_tail = 2`), hàng: `['C', 'D', 'E']` | `3` |

## 3. Công thức ô ghi và ô đầu hàng

- **Ô ghi đơn mới (`enqueue`):** ghi vào `_data[_tail]`, sau đó cập nhật `_tail = (_tail + 1) % _capacity`.
- **Ô của đơn đầu hàng sau khi lấy (`dequeue`):** đọc `_data[_head]`, gán `_data[_head] = None`, sau đó cập nhật `_head = (_head + 1) % _capacity`.
- **Quay về đầu vùng khi chạm ô cuối:** phép chia lấy dư `% _capacity` khiến khi chỉ số đang ở `capacity - 1` (ô cuối), cộng thêm `1` chia dư cho `capacity` sẽ tự vòng về `0` (ô đầu), không cần dồn phần tử.
- **Mở rộng vùng lưu trữ khi đầy (nếu sau này cần):** cấp mảng mới kích thước lớn hơn, rồi duyệt `i` từ `0` đến `_size - 1` để chép lần lượt `_data[(_head + i) % _capacity]` vào mảng mới theo thứ tự `0, 1, ..., _size - 1`, sau đó đặt lại `_head = 0` và `_tail = _size`.

## 4. So với list và pop(0)

- Dùng `list.pop(0)` trên hàng chờ sẽ phải dịch toàn bộ các phần tử phía sau sang trái 1 ô mỗi lần lấy (`O(n)` mỗi `pop(0)`), gây tốn thời gian khi hàng dài và nhiều thao tác.
- Với hàng 50 chỗ qua `200.000` lượt: nếu ở kịch bản chạy thử (`size` tối đa 40, lấy `199.960` lần), tổng số lượt dịch tham chiếu bằng `pop(0)` là `7.998.400` lượt; nếu luôn lấy từ hàng đầy 50 chỗ (`200.000` lần lấy, mỗi lần còn `49` phần tử phía sau), tổng số lượt dịch là `200.000 * 49 = 9.800.000` lượt.
- Dùng hàng chờ vòng cố định không dịch phần tử nào (`0` lượt dịch), mỗi `enqueue` và `dequeue` chỉ tốn `O(1)` nên 200.000 lượt chạy nhanh và ổn định.

## 5. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `KitchenQueue(2)`: `enqueue("A")`, `enqueue("B")`, `enqueue("C")`, rồi `dequeue()` 3 lần | `True`, `True`, `False`; lấy ra `'A'`, `'B'`, `None` | `True`, `True`, `False`; lấy ra `'A'`, `'B'`, `None` |
| `KitchenQueue(3)`: thêm `A, B, C`, lấy 2 đơn, thêm `D, E`, `to_list()` | `['C', 'D', 'E']`, `is_full() == True` | `['C', 'D', 'E']`, `is_full() == True` |
| `KitchenQueue(1)`: thêm/lấy xen kẽ 5 lần | Mỗi lần `enqueue` `True`, thêm dư trả `False`, `dequeue` đúng thứ tự | Mỗi lần `enqueue` `True`, thêm dư trả `False`, `dequeue` đúng thứ tự |
| `KitchenQueue(3)`: `enqueue("A")`, `dequeue()`, kiểm tra `_data` | Mọi phần tử trong `_data` đều là `None` | Mọi phần tử trong `_data` đều là `None` |
| `KitchenQueue(0)` hoặc `KitchenQueue(2.5)` | Báo `ValueError("Sức chứa phải là số nguyên dương")` | Báo `ValueError("Sức chứa phải là số nguyên dương")` |
| 200.000 lượt `enqueue`/`dequeue` với `capacity = 50` (giữ `size <= 40`) | Xong `< 1s`, `size() == 40`, đầu hàng `GF199960` | Xong `< 1s`, `size() == 40`, đầu hàng `GF199960` |

## 6. Độ phức tạp

| Thao tác | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `enqueue(code)` | `O(1)` | `O(1)` |
| `dequeue()` | `O(1)` | `O(1)` |
| `peek()` | `O(1)` | `O(1)` |
| `size()` | `O(1)` | `O(1)` |
| `is_full()` | `O(1)` | `O(1)` |
| `to_list()` | `O(capacity)` (cụ thể `O(size)`) | `O(capacity)` (list kết quả tối đa `capacity` phần tử; vùng `_data` cố định theo `capacity`) |