from typing import List, Optional
from .base_manager import BaseManager
from models import Inventory, Product, Storage
from utils.validators import is_non_negative, is_positive


class InsufficientStockError(Exception):
    # Exception khi không đủ hàng trong kho
    pass


class InventoryManager(BaseManager):
    # Manager quản lý tồn kho
    
    def create_inventory(self, product: Product, storage: Storage,
                        quantity: int = 0, 
                        minimum_stock: Optional[int] = None) -> Inventory:
        # Tạo bản ghi inventory mới
        existing = self.get_inventory(product.id, storage.id)
        if existing:
            raise ValueError(
                f"Đã tồn tại inventory cho sản phẩm '{product.display_name}' "
                f"tại kho '{storage.display_name}'"
            )
        
        if not is_non_negative(quantity):
            raise ValueError("Số lượng không thể âm")
        
        inventory = Inventory(
            product=product,
            storage=storage,
            quantity=quantity,
            minimum_stock=minimum_stock
        )
        
        return self.add(inventory)
    
    def get_inventory(self, product_id: str, storage_id: str) -> Optional[Inventory]:
        # Lấy inventory của 1 sản phẩm tại 1 kho
        for inv in self._items:
            if inv.product_id == product_id and inv.storage_id == storage_id:
                return inv
        return None
    
    def get_or_create_inventory(self, product: Product, storage: Storage,
                               minimum_stock: Optional[int] = None) -> Inventory:
        # Lấy inventory, nếu chưa có thì tạo mới
        inv = self.get_inventory(product.id, storage.id)
        if inv:
            return inv
        
        return self.create_inventory(product, storage, 0, minimum_stock)
    
    def get_by_product(self, product_id: str) -> List[Inventory]:
        # Lấy tất cả inventory của 1 sản phẩm
        return [inv for inv in self._items if inv.product_id == product_id]
    
    def get_by_storage(self, storage_id: str) -> List[Inventory]:
        # Lấy tất cả inventory của 1 kho
        return [inv for inv in self._items if inv.storage_id == storage_id]
    
    def get_total_stock(self, product_id: str) -> int:
        # Tính tổng tồn kho của 1 sản phẩm
        inventories = self.get_by_product(product_id)
        return sum(inv.quantity for inv in inventories)
    
    def add_stock(self, product_id: str, storage_id: str, quantity: int,
                 note: str = "") -> Inventory:
        # Tăng tồn kho
        if not is_positive(quantity):
            raise ValueError("Số lượng phải lớn hơn 0")
        
        inventory = self.get_inventory(product_id, storage_id)
        if not inventory:
            raise ValueError(
                f"Không tìm thấy inventory cho product '{product_id}' "
                f"tại storage '{storage_id}'"
            )
        
        inventory.quantity += quantity
        
        from datetime import datetime
        inventory.last_updated = datetime.now()
        
        if note:
            inventory.note = note
        
        return inventory
    
    def reduce_stock(self, product_id: str, storage_id: str, quantity: int,
                    note: str = "") -> Inventory:
        # Giảm tồn kho
        if not is_positive(quantity):
            raise ValueError("Số lượng phải lớn hơn 0")
        
        inventory = self.get_inventory(product_id, storage_id)
        if not inventory:
            raise ValueError(
                f"Không tìm thấy inventory cho product '{product_id}' "
                f"tại storage '{storage_id}'"
            )
        
        if inventory.quantity < quantity:
            raise InsufficientStockError(
                f"Không đủ hàng! Tồn kho: {inventory.quantity}, "
                f"Cần xuất: {quantity}"
            )
        
        inventory.quantity -= quantity
        
        from datetime import datetime
        inventory.last_updated = datetime.now()
        
        if note:
            inventory.note = note
        
        return inventory
    
    def transfer_stock(self, product_id: str, from_storage_id: str,
                      to_storage_id: str, quantity: int) -> tuple[Inventory, Inventory]:
        # Chuyển kho
        if not is_positive(quantity):
            raise ValueError("Số lượng phải lớn hơn 0")
        
        if from_storage_id == to_storage_id:
            raise ValueError("Không thể chuyển trong cùng 1 kho")
        
        inv_from = self.reduce_stock(
            product_id, from_storage_id, quantity,
            note=f"Chuyển {quantity} sang {to_storage_id}"
        )
        
        inv_to = self.add_stock(
            product_id, to_storage_id, quantity,
            note=f"Nhận {quantity} từ {from_storage_id}"
        )
        
        return inv_from, inv_to
    
    def check_stock_availability(self, product_id: str, storage_id: str,
                                required_quantity: int) -> tuple[bool, int]:
        # Kiểm tra xem có đủ hàng không
        inventory = self.get_inventory(product_id, storage_id)
        if not inventory:
            return False, 0
        
        return inventory.quantity >= required_quantity, inventory.quantity
    
    def get_low_stock_items(self) -> List[Inventory]:
        # Lấy danh sách hàng sắp hết
        result = []
        for inv in self._items:
            if inv.minimum_stock is not None and inv.quantity <= inv.minimum_stock:
                result.append(inv)
        return result
    
    def get_out_of_stock_items(self) -> List[Inventory]:
        # Lấy danh sách hàng đã hết
        return [inv for inv in self._items if inv.quantity == 0]
    
    def get_in_stock_items(self) -> List[Inventory]:
        # Lấy danh sách hàng còn trong kho
        return [inv for inv in self._items if inv.quantity > 0]
    
    def set_minimum_stock(self, inventory_id: str, minimum_stock: int) -> bool:
        # Đặt mức tồn tối thiểu
        inventory = self.get_by_id(inventory_id)
        if not inventory:
            return False
        
        inventory.minimum_stock = minimum_stock
        return True
    
    def set_quantity(self, product_id: str, storage_id: str, 
                    new_quantity: int) -> Inventory:
        # Đặt lại số lượng tồn kho
        if not is_non_negative(new_quantity):
            raise ValueError("Số lượng không thể âm")
        
        inventory = self.get_inventory(product_id, storage_id)
        if not inventory:
            raise ValueError(
                f"Không tìm thấy inventory cho product '{product_id}' "
                f"tại storage '{storage_id}'"
            )
        
        inventory.quantity = new_quantity
        
        from datetime import datetime
        inventory.last_updated = datetime.now()
        
        return inventory
    
    def delete_inventory(self, inventory_id: str) -> bool:
        # Xóa bản ghi inventory
        return self.delete(inventory_id)
    
    def get_statistics(self) -> dict:
        # Lấy thống kê về inventory
        total_items = self.count()
        in_stock = len(self.get_in_stock_items())
        out_of_stock = len(self.get_out_of_stock_items())
        low_stock = len(self.get_low_stock_items())
        
        total_quantity = sum(inv.quantity for inv in self._items)
        
        return {
            "total_records": total_items,
            "in_stock": in_stock,
            "out_of_stock": out_of_stock,
            "low_stock": low_stock,
            "total_quantity": total_quantity
        }