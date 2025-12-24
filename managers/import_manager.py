from typing import List, Optional
from datetime import datetime
from .base_manager import BaseManager
from .inventory_manager import InventoryManager
from models import Import, ImportDetail, Supplier, Storage, User, Product
from models.enums import TransactionStatus
from utils.validators import is_positive, is_non_negative


class ImportManager(BaseManager):
    # Manager quản lý phiếu nhập hàng
    
    def __init__(self, inventory_manager: InventoryManager):
        super().__init__()
        self.inventory_manager = inventory_manager
    
    def create_import(self, supplier: Supplier, storage: Storage,
                     created_by: User, import_date: Optional[datetime] = None,
                     note: str = "") -> Import:
        # Tạo phiếu nhập mới
        import_trans = Import(
            supplier=supplier,
            storage=storage,
            created_by=created_by,
            import_date=import_date,
            status=TransactionStatus.PENDING,
            note=note
        )
        return self.add(import_trans)
    
    def add_import_detail(self, import_id: str, product: Product,
                         quantity: int, unit_price: float,
                         note: str = "") -> ImportDetail:
        # Thêm sản phẩm vào phiếu nhập
        import_trans = self.get_by_id(import_id)
        if not import_trans:
            raise ValueError(f"Không tìm thấy phiếu nhập '{import_id}'")
        
        if import_trans.status != TransactionStatus.PENDING:
            raise ValueError("Chỉ có thể thêm sản phẩm khi phiếu ở trạng thái PENDING")
        
        if not is_positive(quantity):
            raise ValueError("Số lượng phải lớn hơn 0")
        
        if not is_non_negative(unit_price):
            raise ValueError("Giá không thể âm")
        
        detail = ImportDetail(import_trans.id, product, quantity, unit_price, note)
        import_trans.details.append(detail)
        return detail
    
    def get_by_supplier(self, supplier_id: str) -> List[Import]:
        # Lấy phiếu nhập theo nhà cung cấp
        return [imp for imp in self._items if imp.supplier_id == supplier_id]
    
    def get_by_storage(self, storage_id: str) -> List[Import]:
        # Lấy phiếu nhập theo kho
        return [imp for imp in self._items if imp.storage_id == storage_id]
    
    def get_by_status(self, status: TransactionStatus) -> List[Import]:
        # Lấy phiếu nhập theo trạng thái
        return self.filter_by_attribute(status=status)
    
    def get_by_created_by(self, user_id: str) -> List[Import]:
        # Lấy phiếu nhập do 1 user tạo
        return [imp for imp in self._items if imp.created_by_id == user_id]
    
    def approve_import(self, import_id: str, approved_by: User) -> Import:
        # Duyệt phiếu nhập
        import_trans = self.get_by_id(import_id)
        if not import_trans:
            raise ValueError(f"Không tìm thấy phiếu nhập '{import_id}'")
        
        if import_trans.status != TransactionStatus.PENDING:
            raise ValueError("Chỉ có thể duyệt phiếu ở trạng thái PENDING")
        
        if not import_trans.details:
            raise ValueError("Phiếu nhập phải có ít nhất 1 sản phẩm")
        
        import_trans._Import__approved_by = approved_by
        import_trans.approved_at = datetime.now()
        import_trans.status = TransactionStatus.APPROVED
        return import_trans
    
    def complete_import(self, import_id: str) -> Import:
        # Hoàn thành phiếu nhập và cập nhật inventory
        import_trans = self.get_by_id(import_id)
        if not import_trans:
            raise ValueError(f"Không tìm thấy phiếu nhập '{import_id}'")
        
        if import_trans.status != TransactionStatus.APPROVED:
            raise ValueError("Chỉ có thể hoàn thành phiếu đã được duyệt")
        
        for detail in import_trans.details:
            inventory = self.inventory_manager.get_or_create_inventory(
                product=detail.product,
                storage=import_trans.storage
            )
            
            self.inventory_manager.add_stock(
                product_id=detail.product_id,
                storage_id=import_trans.storage_id,
                quantity=detail.quantity,
                note=f"Nhập từ phiếu {import_id}"
            )
        
        import_trans.status = TransactionStatus.COMPLETED
        return import_trans
    
    def cancel_import(self, import_id: str) -> Import:
        # Hủy phiếu nhập
        import_trans = self.get_by_id(import_id)
        if not import_trans:
            raise ValueError(f"Không tìm thấy phiếu nhập '{import_id}'")
        
        if import_trans.status == TransactionStatus.COMPLETED:
            raise ValueError("Không thể hủy phiếu đã hoàn thành")
        
        import_trans.status = TransactionStatus.CANCELLED
        return import_trans
    
    def update_import(self, import_id: str, **kwargs) -> Optional[Import]:
        # Cập nhật thông tin phiếu nhập
        import_trans = self.get_by_id(import_id)
        if not import_trans:
            return None
        
        if import_trans.status != TransactionStatus.PENDING:
            raise ValueError("Chỉ có thể sửa phiếu ở trạng thái PENDING")
        
        return self.update(import_id, **kwargs)
    
    def remove_import_detail(self, import_id: str, detail_id: str) -> bool:
        # Xóa sản phẩm khỏi phiếu nhập
        import_trans = self.get_by_id(import_id)
        if not import_trans:
            return False
        
        if import_trans.status != TransactionStatus.PENDING:
            raise ValueError("Chỉ có thể xóa sản phẩm khi phiếu ở trạng thái PENDING")
        
        for detail in import_trans.details:
            if detail.id == detail_id:
                import_trans.details.remove(detail)
                return True
        
        return False
    
    def delete_import(self, import_id: str) -> bool:
        # Xóa phiếu nhập
        import_trans = self.get_by_id(import_id)
        if not import_trans:
            return False
        
        if import_trans.status in [TransactionStatus.APPROVED, 
                                   TransactionStatus.COMPLETED]:
            raise ValueError(f"Không thể xóa phiếu ở trạng thái {import_trans.status.value}")
        
        return self.delete(import_id)
    
    def get_statistics(self) -> dict:
        # Lấy thống kê về phiếu nhập
        pending = len(self.get_by_status(TransactionStatus.PENDING))
        approved = len(self.get_by_status(TransactionStatus.APPROVED))
        completed = len(self.get_by_status(TransactionStatus.COMPLETED))
        cancelled = len(self.get_by_status(TransactionStatus.CANCELLED))
        
        return {
            "total": self.count(),
            "pending": pending,
            "approved": approved,
            "completed": completed,
            "cancelled": cancelled
        }