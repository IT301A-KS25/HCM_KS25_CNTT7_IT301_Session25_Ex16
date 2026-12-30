# Phân tích và thiết kế: đọc phiếu nhập kho và bảng test báo lỗi

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về hoặc lỗi trong các bẫy |
|---|---|---|---|
| `parse_line` | `line: str` | `(mã, số lượng, đơn giá)` | `ValueError` với đúng 1 trong 5 thông báo lỗi |
| `read_receipt` | `lines: list[str]` | `(items, errors)` | Ghi lỗi từng dòng, không dừng khi gặp dòng sai |
| `check_error_table` | `cases: list[tuple]` | Danh sách số thứ tự dòng không đạt | Không báo `ValueError` hoặc thông báo không khớp |
| `coverage` | `cases: list[tuple]` | Từ điển 5 thông báo và số lần xuất hiện | Thông báo không có trong `MESSAGES` không được tính |

## 2. Giải thuật parse_line và lưu đồ
1. Tách dòng bằng dấu `;`, kiểm tra đúng 3 cột.
2. Xóa khoảng trắng và chuyển mã hàng thành chữ hoa.
3. Kiểm tra mã có dạng `SP` kèm đúng 2 chữ số.
4. Kiểm tra số lượng chỉ gồm chữ số bằng `isdecimal()`.
5. Chuyển số lượng sang `int`, kiểm tra lớn hơn 0.
6. Kiểm tra đơn giá chỉ gồm chữ số.
7. Chuyển đơn giá sang `int` và trả về kết quả.

**Lưu đồ:**
             Bắt đầu
                 |
          Tách dòng bằng ;
                 |
           Đủ 3 cột?
           /       \
        Không       Có
          |          |
       Báo lỗi    Kiểm tra mã
                     |
                 Mã hợp lệ?
                 /       \
              Không       Có
                |          |
             Báo lỗi   Kiểm tra số lượng
                           |
                     Chỉ gồm chữ số?
                       /       \
                    Không       Có
                      |          |
                   Báo lỗi   Chuyển sang int
                                 |
                           Số lượng > 0?
                            /       \
                         Không       Có
                           |          |
                        Báo lỗi   Kiểm tra đơn giá
                                      |
                                Chỉ gồm chữ số?
                                  /       \
                               Không       Có
                                 |          |
                              Báo lỗi   Chuyển sang int
                                            |
                                         Trả kết quả

## 3. Thiết kế bảng ERROR_CASES

| Dòng phiếu | Kiểu sai | Lời báo chờ đợi | Vì sao các kiểm tra trước không báo |
|---|---|---|---|
| `SP01;5` | Thiếu cột | dòng phải có 3 cột | Chưa kiểm tra các trường |
| `""` | Dòng rỗng | dòng phải có 3 cột | Chưa kiểm tra các trường |
| `AB1;5;10` | Mã sai | mã hàng không hợp lệ | Đủ 3 cột |
| `SP1;5;10` | Mã thiếu chữ số | mã hàng không hợp lệ | Đủ 3 cột |
| `SP01;;10` | Số lượng rỗng | số lượng phải là số nguyên | Đủ cột, mã hợp lệ |
| `SP01;-3;10` | Số lượng âm | số lượng phải là số nguyên | Đủ cột, mã hợp lệ |
| `SP01;2.5;10` | Số lượng thập phân | số lượng phải là số nguyên | Đủ cột, mã hợp lệ |
| `SP01;0;10` | Số lượng bằng 0 | số lượng phải lớn hơn 0 | Số lượng là số nguyên |
| `SP01;000;10` | Số lượng bằng 0 | số lượng phải lớn hơn 0 | Số lượng là số nguyên |
| `SP01;5;` | Đơn giá rỗng | đơn giá phải là số nguyên | Các kiểm tra trước hợp lệ |
| `SP01;5;2.5` | Đơn giá thập phân | đơn giá phải là số nguyên | Các kiểm tra trước hợp lệ |
| `SP01;5;-3` | Đơn giá âm | đơn giá phải là số nguyên | Các kiểm tra trước hợp lệ |

**Kết quả coverage:** `[2, 2, 2, 3, 3]`.

Mỗi thông báo có ít nhất 2 trường hợp sai khác nhau và không có dòng phiếu trùng nhau.
## 4. Ba dòng của bảng viết bằng pytest
import pytest

    @pytest.mark.parametrize("line, expected", ERROR_CASES)
    def test_parse_line_error(line, expected):
        with pytest.raises(ValueError, match=f"^{expected}$"):
            parse_line(line)

- `parametrize`: Chạy kiểm thử với tất cả dòng trong `ERROR_CASES`.
- `pytest.raises`: Kiểm tra hàm có phát sinh `ValueError`.
- `match`: Kiểm tra nội dung thông báo lỗi chính xác.

## 5. Một bản viết sai thứ tự kiểm tra và dòng bắt được nó
Ví dụ đầu vào: `AB1;x;y`

Kết quả mong đợi: `mã hàng không hợp lệ`

Nếu kiểm tra số lượng trước mã hàng, chương trình sẽ báo: `số lượng phải là số nguyên`.

**Nguyên nhân:** Chương trình kiểm tra sai thứ tự. Khi một dòng có nhiều lỗi, phải báo lỗi đầu tiên theo thứ tự quy định.

**Thứ tự kiểm tra đúng:**

1. Kiểm tra số lượng cột.
2. Kiểm tra mã hàng.
3. Kiểm tra số lượng là số nguyên.
4. Kiểm tra số lượng lớn hơn 0.
5. Kiểm tra đơn giá là số nguyên.

**Kết luận:** Cần tuân thủ đúng thứ tự kiểm tra để thông báo lỗi chính xác và thống nhất.