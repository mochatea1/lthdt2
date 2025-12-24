"""Validators - Kiểm tra dữ liệu đầu vào"""


def is_valid_phone(phone):
    """Kiểm tra SĐT: 10 số"""
    if not phone or not isinstance(phone, str):
        return False
    if len(phone) != 10:
        return False
    if not phone.isdigit():
        return False
    return True


def is_positive(value):
    """Kiểm tra số dương (> 0)"""
    try:
        return float(value) > 0
    except:
        return False


def is_non_negative(value):
    """Kiểm tra số không âm (>= 0)"""
    try:
        return float(value) >= 0
    except:
        return False


def is_valid_percentage(value):
    """Kiểm tra phần trăm (0-100)"""
    try:
        num = float(value)
        return 0 <= num <= 100
    except:
        return False


def is_not_empty(text):
    """Kiểm tra chuỗi không rỗng"""
    if not isinstance(text, str):
        return False
    return len(text.strip()) > 0


def is_within_range(value, min_val, max_val):
    """Kiểm tra giá trị trong khoảng [min, max]"""
    try:
        num = float(value)
        return min_val <= num <= max_val
    except:
        return False