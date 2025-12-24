from typing import List, Optional
from datetime import datetime
from .base_manager import BaseManager
from .inventory_manager import InventoryManager, InsufficientStockError
from models import Transfer, TransferDetail, Storage, User, Product
from models.enums import TransactionStatus
from utils.validators import is_positive


class TransferManager(BaseManager):
    
    def __init__(self, inventory_manager: InventoryManager):
        super().__init__()
        self.inventory_manager = inventory_manager
    
    def create_transfer(self, from_storage: Storage, to_storage: Storage,
                       created_by: User, transfer_date: Optional[datetime] = None,
                       note: str = "") -> Transfer:
        # Tạo phiếu chuyển kho mới
        transfer_trans = Transfer(
            from_storage=from_storage,
            to_storage=to_storage,
            created_by=created_by,
            transfer_date=transfer_date,
            status=TransactionStatus.PENDING,
            note=note
        )
        return self.add(transfer_trans)
    
    def add_transfer_detail(self, transfer_id: str, product: Product,
                           quantity: int, note: str = "") -> TransferDetail:
        # Thêm sản phẩm vào phiếu chuyển
        transfer_trans = self.get_by_id(transfer_id)
        if not transfer_trans:
            raise ValueError(f"Không tìm thấy phiếu chuyển '{transfer_id}'")
        
        if transfer_trans.status != TransactionStatus.PENDING:
            raise ValueError("Chỉ có thể thêm sản phẩm khi phiếu ở trạng thái PENDING")
        
        if not is_positive(quantity):
            raise ValueError("Số lượng phải lớn hơn 0")
        
        detail = TransferDetail(transfer_trans.id, product, quantity, note)
        transfer_trans.details.append(detail)
        return detail
    
    def get_by_storage(self, storage_id: str) -> List[Transfer]:
        # Lấy tất cả phiếu chuyển liên quan đến 1 kho
        return [trf for trf in self._items 
                if trf.from_storage_id == storage_id or trf.to_storage_id == storage_id]
    
    def get_by_status(self, status: TransactionStatus) -> List[Transfer]:
        # Lấy phiếu chuyển theo trạng thái
        return self.filter_by_attribute(status=status)
    
    def approve_transfer(self, transfer_id: str, approved_by: User) -> Transfer:
        # Duyệt phiếu chuyển
        transfer_trans = self.get_by_id(transfer_id)
        if not transfer_trans:
            raise ValueError(f"Không tìm thấy phiếu chuyển '{transfer_id}'")
        
        if transfer_trans.status != TransactionStatus.PENDING:
            raise ValueError("Chỉ có thể duyệt phiếu ở trạng thái PENDING")
        
        if not transfer_trans.details:
            raise ValueError("Phiếu chuyển phải có ít nhất 1 sản phẩm")
        
        transfer_trans._Transfer__approved_by = approved_by
        transfer_trans.approved_at = datetime.now()
        transfer_trans.status = TransactionStatus.APPROVED
        return transfer_trans
    
    def complete_transfer(self, transfer_id: str) -> Transfer:
        # Hoàn thành phiếu chuyển và cập nhật inventory
        transfer_trans = self.get_by_id(transfer_id)
        if not transfer_trans:
            raise ValueError(f"Không tìm thấy phiếu chuyển '{transfer_id}'")
        
        if transfer_trans.status != TransactionStatus.APPROVED:
            raise ValueError("Chỉ có thể hoàn thành phiếu đã được duyệt")
        
        for detail in transfer_trans.details:
            self.inventory_manager.transfer_stock(
                product_id=detail.product_id,
                from_storage_id=transfer_trans.from_storage_id,
                to_storage_id=transfer_trans.to_storage_id,
                quantity=detail.quantity
            )
        
        transfer_trans.status = TransactionStatus.COMPLETED
        return transfer_trans
    
    def cancel_transfer(self, transfer_id: str) -> Transfer:
        # Hủy phiếu chuyển
        transfer_trans = self.get_by_id(transfer_id)
        if not transfer_trans:
            raise ValueError(f"Không tìm thấy phiếu chuyển '{transfer_id}'")
        
        if transfer_trans.status == TransactionStatus.COMPLETED:
            raise ValueError("Không thể hủy phiếu đã hoàn thành")
        
        transfer_trans.status = TransactionStatus.CANCELLED
        return transfer_trans
    
    def update_transfer(self, transfer_id: str, **kwargs) -> Optional[Transfer]:
        # Cập nhật thông tin phiếu chuyển
        transfer_trans = self.get_by_id(transfer_id)
        if not transfer_trans:
            return None
        
        if transfer_trans.status != TransactionStatus.PENDING:
            raise ValueError("Chỉ có thể sửa phiếu ở trạng thái PENDING")
        
        return self.update(transfer_id, **kwargs)
    
    def delete_transfer(self, transfer_id: str) -> bool:
        # Xóa phiếu chuyển
        transfer_trans = self.get_by_id(transfer_id)
        if not transfer_trans:
            return False
        
        if transfer_trans.status != TransactionStatus.PENDING:
            raise ValueError("Chỉ có thể xóa phiếu ở trạng thái PENDING")
        
        return self.delete(transfer_id)
    
    def get_statistics(self) -> dict:
        # Lấy thống kê về phiếu chuyển
        return {
            "total": self.count(),
            "pending": len(self.get_by_status(TransactionStatus.PENDING)),
            "approved": len(self.get_by_status(TransactionStatus.APPROVED)),
            "completed": len(self.get_by_status(TransactionStatus.COMPLETED)),
            "cancelled": len(self.get_by_status(TransactionStatus.CANCELLED))
        }