"""Đọc phiếu nhập kho trên KiotViet và bảng test cho các dòng phải báo lỗi."""

MESSAGES = [
    "dòng phải có 3 cột",
    "mã hàng không hợp lệ",
    "số lượng phải là số nguyên",
    "số lượng phải lớn hơn 0",
    "đơn giá phải là số nguyên",
]

ERROR_CASES = [
    # Lỗi số cột
    ("SP01;5", MESSAGES[0]),
    ("", MESSAGES[0]),

    # Lỗi mã hàng
    ("AB1;5;10", MESSAGES[1]),
    ("SP1;5;10", MESSAGES[1]),

    # Lỗi số lượng không phải số nguyên
    ("SP01;;10", MESSAGES[2]),
    ("SP01;-3;10", MESSAGES[2]),
    ("SP01;2.5;10", MESSAGES[2]),

    # Lỗi số lượng bằng 0
    ("SP01;0;10", MESSAGES[3]),
    ("SP01;000;10", MESSAGES[3]),

    # Lỗi đơn giá không phải số nguyên
    ("SP01;5;", MESSAGES[4]),
    ("SP01;5;2.5", MESSAGES[4]),
    ("SP01;5;-3", MESSAGES[4]),
]


def parse_line(line):
    """Đọc dòng "mã;số lượng;đơn giá" thành (mã, số lượng, đơn giá); dòng sai thì báo ValueError với lời báo trong MESSAGES."""
    parts = line.split(";")

    if len(parts) != 3:
        raise ValueError(MESSAGES[0])

    ma = parts[0].strip().upper()
    so_luong_text = parts[1].strip()
    don_gia_text = parts[2].strip()

    if not (len(ma) == 4 and ma.startswith("SP") and ma[2:].isdigit()):
        raise ValueError(MESSAGES[1])

    if not so_luong_text.isdecimal():
        raise ValueError(MESSAGES[2])

    so_luong = int(so_luong_text)

    if so_luong == 0:
        raise ValueError(MESSAGES[3])

    if not don_gia_text.isdecimal():
        raise ValueError(MESSAGES[4])

    don_gia = int(don_gia_text)

    return ma, so_luong, don_gia


def read_receipt(lines):
    """Đọc cả phiếu: trả (list dòng hợp lệ đã đọc, list "dòng k: <lời báo lỗi>"); một dòng sai không làm dừng các dòng sau."""
    items = []
    errors = []

    for i in range(len(lines)):
        try:
            item = parse_line(lines[i])
            items.append(item)
        except ValueError as error:
            errors.append(f"dòng {i + 1}: {error}")

    return items, errors


def check_error_table(cases):
    """List số thứ tự (từ 1) các dòng (line, text) KHÔNG đạt: parse_line không báo ValueError, hoặc lời báo khác text."""
    failed = []

    for i in range(len(cases)):
        line = cases[i][0]
        expected = cases[i][1]

        try:
            parse_line(line)
        except ValueError as error:
            if str(error) != expected:
                failed.append(i + 1)
        else:
            failed.append(i + 1)

    return failed


def coverage(cases):
    """Từ điển lời báo lỗi → số dòng của bảng chờ lời báo đó, đủ cả năm lời báo của MESSAGES."""
    result = {}

    for message in MESSAGES:
        result[message] = 0

    for line, expected in cases:
        if expected in result:
            result[expected] += 1

    return result

if __name__ == "__main__":
    receipt = ["SP01;5;20", " sp07 ; 12 ; 0", "SP02;0;15", "SP3;4;10", "SP04;ba;10", "SP05;2", "SP06;3;x"]
    items, errors = read_receipt(receipt)
    print(items)
    for error in errors:
        print(error)
    print("Bảng lỗi của bạn:", len(ERROR_CASES), "dòng, không đạt:", check_error_table(ERROR_CASES))
    print(sorted(coverage(ERROR_CASES).values()))
