from enum import Enum

class Position(Enum):
    # Chức vụ của User
    STAFF = "Nhân viên"
    MANAGER = "Quản lý"
        
    def __str__(self):
        return self.value

class TransactionStatus(Enum):
    # Trạng thái giao dịch (Import/Export/Transfer)
    PENDING = "Chờ duyệt"
    APPROVED = "Đã duyệt"
    IN_TRANSIT = "Đang vận chuyển"
    COMPLETED = "Hoàn thành"
    CANCELLED = "Đã hủy"

    def __str__(self):
        return self.value