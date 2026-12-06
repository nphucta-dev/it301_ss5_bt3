"""Các hàm nghiệp vụ kiểm tra vận đơn J&T (không nhập/xuất console)."""

FORMAT_ERROR = "Mã vận đơn phải gồm JT và 10 chữ số"
CHECKSUM_ERROR = "Mã vận đơn sai chữ số kiểm tra"


def clean(text):
    """Bỏ khoảng trắng, dấu gạch ngang và chuyển chữ thành chữ hoa."""
    if not text:
        return ""
    if text[0].isspace() or text[0] == "-":
        return clean(text[1:])
    return text[0].upper() + clean(text[1:])


def luhn_sum(digits, double=False):
    """Tính tổng Luhn từ phải sang trái bằng đệ quy."""
    if not digits:
        return 0
    value = int(digits[-1])
    if double:
        value *= 2
        if value > 9:
            value -= 9
    return value + luhn_sum(digits[:-1], not double)


def _is_digits(text):
    """Chỉ chấp nhận các chữ số ASCII 0-9."""
    if not text:
        return True
    return '0' <= text[0] <= '9' and _is_digits(text[1:])


def _valid_format(code):
    return len(code) == 12 and code.startswith('JT') and _is_digits(code[2:])


def is_valid(code):
    """Trả True nếu mã đúng dạng và đúng chữ số kiểm tra."""
    code = clean(code)
    return _valid_format(code) and luhn_sum(code[2:], False) % 10 == 0


def validate(code):
    """Trả mã chuẩn hóa; ném ValueError nếu sai dạng hoặc checksum."""
    code = clean(code)
    if not _valid_format(code):
        raise ValueError(FORMAT_ERROR)
    if luhn_sum(code[2:], False) % 10 != 0:
        raise ValueError(CHECKSUM_ERROR)
    return code


def check_digit(digits):
    """Tính chữ số kiểm tra dạng chuỗi từ 9 chữ số đầu."""
    digits = clean(digits)
    if len(digits) != 9 or not _is_digits(digits):
        raise ValueError('Phải nhập đúng 9 chữ số đầu')
    return str((-luhn_sum(digits, True)) % 10)


def make_code(digits):
    """Tạo mã vận đơn đầy đủ từ 9 chữ số đầu."""
    digits = clean(digits)
    return 'JT' + digits + check_digit(digits)


def invalid_codes(codes):
    """Trả các mã sai theo thứ tự đầu vào, giữ nguyên mã gốc."""
    if not codes:
        return []
    first = codes[0]
    if not is_valid(first):
        return [first] + invalid_codes(codes[1:])
    return invalid_codes(codes[1:])


def make_parcels():
    """Ba đơn minh họa; thay bằng dữ liệu gốc khi có file khung."""
    return [
        ['JT8402193752', 'Nguyễn Văn An'],
        [make_code('123456789'), 'Trần Thị Bình'],
        [make_code('987654321'), 'Lê Minh Châu'],
    ]


def _has_code(parcels, code, index=0):
    if index == len(parcels):
        return False
    return parcels[index][0] == code or _has_code(parcels, code, index + 1)


def receive(parcels, code, receiver):
    """Thêm đơn hợp lệ; trả mã đã nhận. Lỗi không làm thay đổi list."""
    code = validate(code)
    if _has_code(parcels, code):
        raise ValueError('Mã vận đơn đã được nhận')
    receiver = receiver.strip()
    if not receiver:
        raise ValueError('Người nhận không được để trống')
    parcels.append([code, receiver])
    return code
