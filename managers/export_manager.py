from typing import List, Optional
from datetime import datetime
from .base_manager import BaseManager
from .inventory_manager import InventoryManager, InsufficientStockError
from models import Export, ExportDetail, Supplier, Representative, Storage, User, Product
from models.enums import TransactionStatus
from utils.validators import is_positive, is_non_negative, is_valid_percentage


class ExportManager(BaseManager):
    # Manager quản lý phiếu xuất hàng
    
    def __init__(self, inventory_manager: InventoryManager):
        super().__init__()
        self.inventory_manager = inventory_manager
    
    def create_export(self, supplier: Supplier, representative: Representative,
                     storage: Storage, delivery_address: str, created_by: User,
                     export_date: Optional[datetime] = None,
                     note: str = "") -> Export:
        # Tạo phiếu xuất mới
        export_trans = Export(
            supplier=supplier,
            representative=representative,
            storage=storage,
            delivery_address=delivery_address,
            created_by=created_by,
            export_date=export_date,
            status=TransactionStatus.PENDING,
            note=note
        )
        return self.add(export_trans)
    
    def add_export_detail(self, export_id: str, product: Product,
                         quantity: int, unit_price: float,
                         discount: float = 0, note: str = "") -> ExportDetail:
        # Thêm sản phẩm vào phiếu xuất
        export_trans = self.get_by_id(export_id)
        if not export_trans:
            raise ValueError(f"Không tìm thấy phiếu xuất '{export_id}'")
        
        if export_trans.status != TransactionStatus.PENDING:
            raise ValueError("Chỉ có thể thêm sản phẩm khi phiếu ở trạng thái PENDING")
        
        if not is_positive(quantity):
            raise ValueError("Số lượng phải lớn hơn 0")
        
        if not is_non_negative(unit_price):
            raise ValueError("Giá không thể âm")
        
        if not is_valid_percentage(discount):
            raise ValueError("Giảm giá phải trong khoảng 0-100")
        
        detail = ExportDetail(export_trans.id, product, quantity, unit_price, discount, note)
        export_trans.details.append(detail)
        return detail
    
    def get_by_supplier(self, supplier_id: str) -> List[Export]:
        # Lấy phiếu xuất theo nhà cung cấp
        return [exp for exp in self._items if exp.supplier_id == supplier_id]
    
    def get_by_storage(self, storage_id: str) -> List[Export]:
        # Lấy phiếu xuất theo kho
        return [exp for exp in self._items if exp.storage_id == storage_id]
    
    def get_by_status(self, status: TransactionStatus) -> List[Export]:
        # Lấy phiếu xuất theo trạng thái
        return self.filter_by_attribute(status=status)
    
    def get_by_created_by(self, user_id: str) -> List[Export]:
        # Lấy phiếu xuất do 1 user tạo
        return [exp for exp in self._items if exp.created_by_id == user_id]
    
    def validate_stock(self, export_id: str) -> tuple[bool, List[dict]]:
        # Kiểm tra đủ hàng để xuất không
        export_trans = self.get_by_id(export_id)
        if not export_trans:
            return False, []
        
        missing_items = []
        
        for detail in export_trans.details:
            available, current = self.inventory_manager.check_stock_availability(
                detail.product_id,
                export_trans.storage_id,
                detail.quantity
            )
            
            if not available:
                missing_items.append({
                    "product_id": detail.product_id,
                    "product_name": detail.product.display_name,
                    "required": detail.quantity,
                    "available": current,
                    "shortage": detail.quantity - current
                })
        
        return len(missing_items) == 0, missing_items
    
    def approve_export(self, export_id: str, approved_by: User) -> Export:
        # Duyệt phiếu xuất
        export_trans = self.get_by_id(export_id)
        if not export_trans:
            raise ValueError(f"Không tìm thấy phiếu xuất '{export_id}'")
        
        if export_trans.status != TransactionStatus.PENDING:
            raise ValueError("Chỉ có thể duyệt phiếu ở trạng thái PENDING")
        
        if not export_trans.details:
            raise ValueError("Phiếu xuất phải có ít nhất 1 sản phẩm")
        
        valid, missing = self.validate_stock(export_id)
        if not valid:
            error_msg = "Không đủ hàng:\n"
            for item in missing:
                error_msg += f"  - {item['product_name']}: Cần {item['required']}, Còn {item['available']}\n"
            raise InsufficientStockError(error_msg)
        
        export_trans._Export__approved_by = approved_by
        export_trans.approved_at = datetime.now()
        export_trans.status = TransactionStatus.APPROVED
        return export_trans
    
    def complete_export(self, export_id: str) -> Export:
        # Hoàn thành phiếu xuất và cập nhật inventory
        export_trans = self.get_by_id(export_id)
        if not export_trans:
            raise ValueError(f"Không tìm thấy phiếu xuất '{export_id}'")
        
        if export_trans.status != TransactionStatus.APPROVED:
            raise ValueError("Chỉ có thể hoàn thành phiếu đã được duyệt")
        
        valid, missing = self.validate_stock(export_id)
        if not valid:
            error_msg = "Không đủ hàng:\n"
            for item in missing:
                error_msg += f"  - {item['product_name']}: Cần {item['required']}, Còn {item['available']}\n"
            raise InsufficientStockError(error_msg)
        
        for detail in export_trans.details:
            self.inventory_manager.reduce_stock(
                product_id=detail.product_id,
                storage_id=export_trans.storage_id,
                quantity=detail.quantity,
                note=f"Xuất từ phiếu {export_id}"
            )
        
        export_trans.status = TransactionStatus.COMPLETED
        return export_trans
    
    def cancel_export(self, export_id: str) -> Export:
        # Hủy phiếu xuất
        export_trans = self.get_by_id(export_id)
        if not export_trans:
            raise ValueError(f"Không tìm thấy phiếu xuất '{export_id}'")
        
        if export_trans.status == TransactionStatus.COMPLETED:
            raise ValueError("Không thể hủy phiếu đã hoàn thành")
        
        export_trans.status = TransactionStatus.CANCELLED
        return export_trans
    
    def update_export(self, export_id: str, **kwargs) -> Optional[Export]:
        # Cập nhật thông tin phiếu xuất
        export_trans = self.get_by_id(export_id)
        if not export_trans:
            return None
        
        if export_trans.status != TransactionStatus.PENDING:
            raise ValueError("Chỉ có thể sửa phiếu ở trạng thái PENDING")
        
        return self.update(export_id, **kwargs)
    
    def remove_export_detail(self, export_id: str, detail_id: str) -> bool:
        # Xóa sản phẩm khỏi phiếu xuất
        export_trans = self.get_by_id(export_id)
        if not export_trans:
            return False
        
        if export_trans.status != TransactionStatus.PENDING:
            raise ValueError("Chỉ có thể xóa sản phẩm khi phiếu ở trạng thái PENDING")
        
        for detail in export_trans.details:
            if detail.id == detail_id:
                export_trans.details.remove(detail)
                return True
        
        return False
    
    def delete_export(self, export_id: str) -> bool:
        # Xóa phiếu xuất
        export_trans = self.get_by_id(export_id)
        if not export_trans:
            return False
        
        if export_trans.status in [TransactionStatus.APPROVED, 
                                   TransactionStatus.COMPLETED]:
            raise ValueError(f"Không thể xóa phiếu ở trạng thái {export_trans.status.value}")
        
        return self.delete(export_id)
    
    def get_statistics(self) -> dict:
        # Lấy thống kê về phiếu xuất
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