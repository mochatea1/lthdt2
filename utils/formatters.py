"""Formatters - Format dữ liệu để hiển thị"""

from datetime import datetime


class Currency:
    
    @staticmethod
    def format(amount, show_currency=True):
        # Format: 1500000 -> 1,500,000đ
        amount = int(round(amount))
        formatted = f"{amount:,}"
        if show_currency:
            formatted += "đ"
        return formatted
    
    @staticmethod
    def parse(amount_str):
        # Parse: "1,500,000đ" -> 1500000.0
        cleaned = amount_str.replace(",", "").replace("đ", "").replace(" ", "").strip()
        try:
            return float(cleaned)
        except ValueError:
            return 0.0
    
    @staticmethod
    def calculate_discount(original_price, discount_percent):
        # Tính giảm giá: trả về (giá sau giảm, tiền được giảm)
        discount_amount = original_price * (discount_percent / 100)
        final_price = original_price - discount_amount
        return final_price, discount_amount


def format_date(date):
    # Format ngày: datetime -> 25/12/2024
    if date is None:
        return ""
    return date.strftime("%d/%m/%Y")


def format_datetime(dt):
    # Format ngày giờ: datetime -> 25/12/2024 14:30
    if dt is None:
        return ""
    return dt.strftime("%d/%m/%Y %H:%M")


def format_time(dt):
    # Format giờ: datetime -> 14:30:45
    if dt is None:
        return ""
    return dt.strftime("%H:%M:%S")


def format_phone(phone):
    # Format SĐT: 0912345678 -> 091 234 5678
    cleaned = phone.replace(' ', '').replace('-', '').replace('.', '')
    if len(cleaned) == 10 and cleaned.startswith('0'):
        return f"{cleaned[:3]} {cleaned[3:6]} {cleaned[6:]}"
    return phone


def format_percentage(value, decimals=1):
    # Format phần trăm: 15.567 -> 15.6%
    return f"{value:.{decimals}f}%"


def truncate_text(text, max_length=50):
    # Cắt ngắn text: "Đây là text dài..." -> "Đây là..."
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."