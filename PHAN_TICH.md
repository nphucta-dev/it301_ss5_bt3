# PHÂN TÍCH VÀ THIẾT KẾ — J&T WAYBILL CHECK CLI

## 1. Cấu trúc dữ liệu

Danh sách `parcels` chứa các đơn đã nhận. Mỗi đơn có dạng `[code, receiver]`, trong đó `code` là mã đã chuẩn hóa (JT và 10 chữ số ASCII), `receiver` là tên người nhận đã bỏ khoảng trắng ở hai đầu. Mã không được trùng. `make_parcels()` trả danh sách mới gồm ba đơn minh họa.

## 2. Input/Output và xử lý dữ liệu biên

| Chức năng | Input | Output bình thường | Lỗi và trường hợp biên |
| --- | --- | --- | --- |
| 1.1 Kiểm tra mã | Chuỗi mã | `Mã JT8402193752 hợp lệ.` | Chuẩn hóa chữ thường, khoảng trắng, gạch ngang; sai dạng (kể cả rỗng): `Lỗi: Mã vận đơn phải gồm JT và 10 chữ số`; sai checksum: `Mã JT8402193753 sai chữ số kiểm tra.` |
| 1.2 Tính mã | 9 chữ số đầu | `Mã đầy đủ: JT2604559019` | Thiếu/thừa số, có chữ cái, rỗng: `Lỗi: Phải nhập đúng 9 chữ số đầu` |
| 2. Nhận đơn | Mã, người nhận | Thêm vào cuối danh sách; `Đã nhận đơn <mã>.` | Sai dạng hoặc checksum, mã trùng, tên trống: báo lỗi, không thêm đơn |
| 3. Kiểm tra lô | Các mã cách nhau bằng dấu phẩy | `Hợp lệ <a>/<n> mã.`; `Mã sai: ...` nếu có | Lô rỗng: `Hợp lệ 0/0 mã.`; lô toàn đúng: không in dòng mã sai; phần tử rỗng trong lô không rỗng là mã sai; giữ thứ tự các mã sai |
| 4. Xem đơn | Lựa chọn 4 | In mã, người nhận, tổng số đơn | Danh sách rỗng: tổng 0 |
| 5. Thoát | Lựa chọn 5 | `Tạm biệt!` | Kết thúc chương trình |

Menu phụ sai: `Lựa chọn không hợp lệ.`

Menu chính sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`

Khi nhận đơn, sai checksum có nội dung lỗi `Mã vận đơn sai chữ số kiểm tra`. Hàm nghiệp vụ ném `ValueError`, CLI thêm tiền tố `Lỗi: `; nhận trùng và tên trống tương tự. Không gọi `input()` hoặc `print()` trong `van_don.py`.

## 3. Luồng chương trình (mã giả)

```text
parcels = make_parcels()
LẶP menu chính:
    In menu và đọc lựa chọn
    THỬ:
        1: đọc menu phụ
           1: chuẩn hóa mã; kiểm tra dạng rồi checksum; in kết quả
           2: đọc 9 chữ số, tính chữ số kiểm tra và ghép mã
           khác: báo lỗi menu phụ
        2: nhập mã và người nhận
           chuẩn hóa và kiểm tra mã, kiểm tra trùng, kiểm tra tên
           nếu tất cả hợp lệ: thêm vào danh sách và in kết quả
        3: tách chuỗi thành danh sách mã bằng đệ quy
           bad = invalid_codes(codes)
           in len(codes) - len(bad) trên tổng len(codes)
           nếu bad không rỗng: in danh sách mã sai
        4: in danh sách đã nhận bằng đệ quy
        5: thoát
        khác: báo lỗi menu chính
    BẮT ValueError / RecursionError: in lỗi rồi quay lại menu
```

Vòng lặp chỉ sử dụng để duy trì menu, không dùng để xử lý chuỗi hay danh sách nghiệp vụ.

## 4. Thiết kế ba hàm đệ quy

### 4.1. clean(text)

- Trường hợp cơ sở: chuỗi rỗng, trả `""`.
- Bước đệ quy: xét ký tự đầu. Nếu là khoảng trắng hoặc dấu gạch ngang, bỏ qua. Nếu không, viết hoa ký tự rồi nối kết quả `clean(text[1:])`.
- Điều kiện dừng: mỗi lần gọi giảm độ dài chuỗi đi 1, cuối cùng còn chuỗi rỗng.
- Ví dụ `clean("jt 8402-1937-52")` trả `JT8402193752`. Không dùng `replace`.

### 4.2. luhn_sum(digits, double)

- Trường hợp cơ sở: không còn chữ số, trả 0.
- Bước đệ quy: lấy chữ số cuối; nếu `double` là True thì nhân 2, nếu lớn hơn 9 thì trừ 9. Cộng giá trị này với `luhn_sum(digits[:-1], not double)`.
- Điều kiện dừng: mỗi lần gọi bỏ một chữ số cuối; cờ gấp đôi luân phiên False/True.
- Hàm nhận chuỗi chữ số hợp lệ (được kiểm tra trước khi gọi từ nghiệp vụ).

### 4.3. invalid_codes(codes)

- Trường hợp cơ sở: danh sách rỗng, trả `[]`.
- Bước đệ quy: kiểm tra mã đầu tiên bằng `is_valid`. Nếu sai, đặt mã gốc vào đầu kết quả đệ quy của phần còn lại; nếu đúng, chỉ trả kết quả phần còn lại.
- Điều kiện dừng: mỗi lời gọi giảm số mã đi 1.
- Thứ tự được bảo toàn vì phần tử sai hiện tại được đặt trước các phần tử sai phía sau. Không sửa list gốc.

## 5. Chạy tay luhn_sum("8402193752", False)

| Tầng | digits | Chữ số cuối | Gấp đôi? | Giá trị cộng | Tổng trả về của tầng |
| ---: | --- | ---: | --- | ---: | ---: |
| 1 | 8402193752 | 2 | False | 2 | 40 |
| 2 | 840219375 | 5 | True | 1 (10-9) | 38 |
| 3 | 84021937 | 7 | False | 7 | 37 |
| 4 | 8402193 | 3 | True | 6 | 30 |
| 5 | 840219 | 9 | False | 9 | 24 |
| 6 | 84021 | 1 | True | 2 | 15 |
| 7 | 8402 | 2 | False | 2 | 13 |
| 8 | 840 | 0 | True | 0 | 11 |
| 9 | 84 | 4 | False | 4 | 11 |
| 10 | 8 | 8 | True | 7 (16-9) | 7 |
| 11 | chuỗi rỗng | — | False | 0 | 0 |

Tổng = 2 + 1 + 7 + 6 + 9 + 2 + 2 + 0 + 4 + 7 = 40. Vì 40 % 10 = 0, mã hợp lệ.

## 6. Tính chữ số kiểm tra

Với 9 chữ số đầu, chữ số bên phải nhất của phần này sẽ ở vị trí thứ hai tính từ phải của mã đầy đủ, nên gọi `luhn_sum(digits, True)`.

Gọi s là tổng này. Chọn chữ số kiểm tra c = (10 - s % 10) % 10, tương đương (-s) % 10 trong Python. Khi đó (s + c) % 10 = 0.

Ví dụ `260455901`: s = 31, c = 9. Mã đầy đủ `JT2604559019`, tổng 40.

## 7. Độ phức tạp

Với chuỗi n ký tự, các lát cắt `text[1:]` có độ dài n-1, n-2, ..., 1, 0. Tổng số ký tự phải chép theo mô hình của đề:

`(n-1) + (n-2) + ... + 1 + 0 = n(n-1)/2`.

Ví dụ n = 10: 45 ký tự. Thời gian sao chép là Θ(n²), tức O(n²). Phép nối chuỗi khi trả kết quả cũng có thể tốn O(n²) tổng cộng. Không được kết luận O(n) chỉ vì có n lời gọi. Call stack có O(n) frame; các lát cắt đồng thời tồn tại có thể chiếm O(n²) ký tự.

| Hàm | Thời gian xấu nhất | Bộ nhớ phụ xấu nhất |
| --- | --- | --- |
| clean | O(n²) | O(n²) gồm các chuỗi cắt, stack O(n) |
| luhn_sum | O(n²) với chuỗi độ dài tùy ý | O(n²) gồm lát cắt; stack O(n) |
| invalid_codes | O(m²) với m mã có độ dài giới hạn | O(m²) gồm các list cắt |
| _has_code | O(m) với m đơn đã nhận | O(m) stack |
| receive | O(m) với mã, tên có độ dài giới hạn | O(m) stack |

Với mã đúng dạng có 10 chữ số, Luhn là O(1) theo số đơn. Với độ dài mã nhập không bị chặn, còn phải tính chi phí chuẩn hóa mỗi mã. Python có giới hạn độ sâu đệ quy; CLI bắt RecursionError và quay lại menu khi đầu vào quá dài. Bài tập này ưu tiên đệ quy và slicing theo yêu cầu, không phải thiết kế tối ưu cho lô rất lớn.

## 8. Kiểm thử và giả định

Không có file khung `van_don.py` và bộ chấm `kiem_tra.py` của giảng viên. Ba đơn mẫu, chữ ký các hàm ngoài các tên đã biết, kiểu trả về của receive/check_digit và nội dung thông báo chưa được trích dẫn được tự chọn cho phiên bản độc lập. Hàm invalid_codes giữ nguyên mã sai đầu vào; CLI bỏ khoảng trắng hai đầu từng phần tử sau khi tách. Mã sai dạng ở chế độ kiểm tra một mã được báo riêng với mã đúng dạng nhưng sai checksum.

Bộ kiểm thử tự xây dựng nằm trong `tu_kiem_tra.py`, không thay thế bộ chấm gốc.

Kết quả chạy `python tu_kiem_tra.py`: 7/7 nhóm kiểm thử độc lập đạt (bao gồm chạy CLI qua subprocess, nhập sai rồi tiếp tục). Chưa xác nhận bộ chấm chính thức.
