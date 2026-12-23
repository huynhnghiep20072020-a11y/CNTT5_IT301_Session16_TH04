# Phân tích và thiết kế: thứ tự lên máy bay Vietjet

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem thứ tự lên máy bay | Không cần nhập thêm | In danh sách theo thứ tự ưu tiên dạng `<STT>. <mã vé> \| <nhóm> \| ghế <ghế>` (không sửa danh sách check-in gốc) | Khi danh sách chờ trống: `Không còn khách chờ` |
| 2. Check-in hành khách | Mã vé (`str`, `VJ` + 4 chữ số), Nhóm (`str`: `Hỗ trợ đặc biệt` / `SkyBoss` / `Thường`), Ghế (`str`: hàng `1-40` + chữ `A-F`) | `Đã check-in <MÃ VÉ>` (lưu dạng chuẩn: mã và ghế viết hoa, nhóm chuẩn theo `GROUPS`) | Mã vé sai (`VN1008`...): `Lỗi: Mã vé phải có dạng VJ và 4 chữ số`; Mã trùng (`vj1002`): `Lỗi: Hành khách đã check-in: <mã>`; Nhóm sai (`VIP`): `Lỗi: Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường`; Ghế sai (`0A`, `41A`, `12G`, `A12`, `12`, rỗng): `Lỗi: Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F`; Ghế trùng (`31f`): `Lỗi: Ghế <ghế> đã có người` |
| 3. Mời khách lên máy bay | Số khách `k` (`str` số nguyên từ `1` đến `n`) | `Mời lên máy bay: <mã 1>, <mã 2>, ...` và xóa `k` khách đó khỏi danh sách chờ | Hết khách chờ: `Không còn khách chờ`; `k <= 0`, `k > n` hoặc không phải số nguyên: `Lỗi: Số khách phải từ 1 đến <n>` (danh sách chờ không đổi) |
| 4. Thoát / Menu chính | Lựa chọn menu chính (`str`: `"1"`..`"4"`) | Chọn `4`: in `Còn <n> khách chờ. Tạm biệt!` và thoát | Chọn khác `1..4`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

## 2. Luồng chương trình

1. Khởi tạo danh sách hành khách mẫu `passengers = make_passengers()`.
2. Lặp vô hạn cho đến khi người dùng chọn `4`:
   - Gọi `show_menu()` in menu chính (`1`–`4`).
   - Đọc `choice = input("Chọn chức năng (1-4): ").strip()`.
   - **Nếu `choice == "1"` (Xem thứ tự lên máy bay)**:
     - Gọi `ordered = boarding_order(passengers)` (Insertion sort trên bản chép).
     - Nếu `ordered` rỗng in `Không còn khách chờ`; ngược lại in từng dòng `<STT>. <mã vé> | <nhóm> | ghế <ghế>`.
   - **Nếu `choice == "2"` (Check-in hành khách)**:
     - Nhập mã vé, nhóm, ghế.
     - Gọi `check_in(passengers, ticket, group, seat)` trong `try ... except ValueError`: hợp lệ in `Đã check-in <MÃ VÉ>`, lỗi in `Lỗi: <thông báo>`.
   - **Nếu `choice == "3"` (Mời khách lên máy bay)**:
     - Nếu `passengers` rỗng in `Không còn khách chờ`.
     - Ngược lại nhập `k_text`, gọi `board(passengers, k_text)` trong `try ... except ValueError`: hợp lệ in `Mời lên máy bay: <danh sách mã nối bằng ", ">`, lỗi in `Lỗi: <thông báo>`.
   - **Nếu `choice == "4"` (Thoát)**:
     - In `Còn <số khách chờ> khách chờ. Tạm biệt!` và `break`.
   - **Khác**: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.`.

## 3. Khóa so sánh ba tiêu chí

Mỗi hành khách có dạng `[ticket, group, seat]`. Yêu cầu xếp tăng dần theo thứ tự lên máy bay gồm 3 tiêu chí:
1. **Nhóm ưu tiên** (tăng dần theo hạng): `Hỗ trợ đặc biệt -> 0`, `SkyBoss -> 1`, `Thường -> 2` (lấy qua `group_rank(group)`).
2. **Hàng ghế** (**giảm dần**, hàng cuối lên trước, ví dụ hàng `31` lên trước hàng `12`).
3. **Chữ ghế** (tăng dần từ `A` đến `F`, ví dụ `31A` trước `31F`).

**Cách xử lý hàng ghế giảm dần trong khi hai tiêu chí kia tăng dần**:
- Đảo dấu số hàng ghế thành **`-row`** (số nguyên âm). Khi đó hàng lớn hơn (ví dụ `31`) sẽ có giá trị `-31 < -12`, nên xếp **tăng dần** theo tuple:
  ```python
  key(passenger) = (group_rank(group), -row, letter)
  ```
- Nhờ dùng chung một chiều so sánh **tăng dần** trên tuple 3 phần tử, Python tự so sánh lần lượt từ trái sang phải: hạng nhóm nhỏ hơn trước -> cùng nhóm thì `-row` nhỏ hơn (tức `row` lớn hơn) trước -> cùng hàng thì chữ ghế nhỏ hơn (`A`..`F`) trước.

## 4. Insertion sort: giải thuật, lưu đồ, chạy tay

### Giải thuật Insertion sort từng bước (`boarding_order(passengers)`)
- **B1**: Sao chép `result = [p[:] for p in passengers]` để không sửa danh sách gốc.
- **B2**: Lặp `i` từ `1` đến `len(result) - 1`:
  - Lưu `current = result[i]` và `current_key = _boarding_key(current)`.
  - Khởi tạo `j = i - 1`.
  - Lặp chừng nào `j >= 0` và `_boarding_key(result[j]) > current_key`:
    - Dịch `result[j + 1] = result[j]`.
    - Giảm `j -= 1`.
  - Đặt `result[j + 1] = current`.
- **B3**: Trả về `result`.

### Lưu đồ Insertion sort
```mermaid
flowchart TD
    A["Bắt đầu boarding_order(passengers)"] --> B["Sao chép passengers -> result; i = 1"]
    B --> C{"i < len(result)?"}
    C -- Sai --> K["Trả về result"]
    C -- Đúng --> D["current = result[i]; key = _boarding_key(current); j = i - 1"]
    D --> E{"j >= 0 và _boarding_key(result[j]) > key?"}
    E -- Đúng --> F["result[j + 1] = result[j]; j -= 1"]
    F --> E
    E -- Sai --> G["result[j + 1] = current; i += 1"]
    G --> C
```

### Chạy tay trên 6 khách mẫu
Khóa `(nhóm, -hàng, chữ)` của 6 khách mẫu theo thứ tự check-in ban đầu:
- `VJ1001`: `(2, -12, 'C')`
- `VJ1002`: `(1, -2, 'A')`
- `VJ1003`: `(2, -31, 'F')`
- `VJ1004`: `(0, -18, 'B')`
- `VJ1005`: `(2, -31, 'A')`
- `VJ1006`: `(1, -1, 'C')`

| Bước `i` | Phần tử chèn `current` (khóa) | Các phần tử bị dịch sang phải | Vị trí đặt | Danh sách `result` sau bước `i` |
|---|---|---|---|---|
| Khởi đầu | — | — | — | `[VJ1001, VJ1002, VJ1003, VJ1004, VJ1005, VJ1006]` |
| `i = 1` | `VJ1002` `(1, -2, 'A')` | `VJ1001` | `0` | `[VJ1002, VJ1001, VJ1003, VJ1004, VJ1005, VJ1006]` |
| `i = 2` | `VJ1003` `(2, -31, 'F')` | `VJ1001` | `1` | `[VJ1002, VJ1003, VJ1001, VJ1004, VJ1005, VJ1006]` |
| `i = 3` | `VJ1004` `(0, -18, 'B')` | `VJ1001, VJ1003, VJ1002` | `0` | `[VJ1004, VJ1002, VJ1003, VJ1001, VJ1005, VJ1006]` |
| `i = 4` | `VJ1005` `(2, -31, 'A')` | `VJ1001, VJ1003` | `2` | `[VJ1004, VJ1002, VJ1005, VJ1003, VJ1001, VJ1006]` |
| `i = 5` | `VJ1006` `(1, -1, 'C')` | `VJ1001, VJ1003, VJ1005` | `2` | `[VJ1004, VJ1002, VJ1006, VJ1005, VJ1003, VJ1001]` |

- **Thứ tự kết quả cuối cùng**:
  1. `VJ1004 | Hỗ trợ đặc biệt | ghế 18B`
  2. `VJ1002 | SkyBoss | ghế 2A`
  3. `VJ1006 | SkyBoss | ghế 1C`
  4. `VJ1005 | Thường | ghế 31A`
  5. `VJ1003 | Thường | ghế 31F`
  6. `VJ1001 | Thường | ghế 12C`
