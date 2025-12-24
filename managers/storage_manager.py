from typing import List, Optional
from .base_manager import BaseManager
from models import Storage, User, Position
from utils.validators import is_not_empty


class StorageManager(BaseManager):
    # Manager quản lý kho hàng
    
    def create_storage(self, display_name: str, location: str,
                      manager: User, note: str = "") -> Storage:
        # Tạo kho mới
        if not is_not_empty(display_name):
            raise ValueError("Tên kho không được để trống")
        
        if not is_not_empty(location):
            raise ValueError("Vị trí không được để trống")
        
        if manager.position != Position.MANAGER:
            raise ValueError("Chỉ User có position MANAGER mới có thể quản lý kho")
        
        if not manager.is_active:
            raise ValueError("Manager phải ở trạng thái active")
        
        storage = Storage(
            display_name=display_name.strip(),
            location=location.strip(),
            manager=manager,
            note=note.strip()
        )
        
        return self.add(storage)
    
    def get_by_name(self, display_name: str) -> Optional[Storage]:
        # Tìm storage theo tên
        name_lower = display_name.lower()
        for storage in self._items:
            if storage.display_name.lower() == name_lower:
                return storage
        return None
    
    def get_by_manager(self, manager_id: str) -> List[Storage]:
        # Lấy danh sách kho do 1 manager quản lý
        return [s for s in self._items if s.manager_id == manager_id]
    
    def get_by_location(self, location_keyword: str) -> List[Storage]:
        # Tìm kho theo vị trí
        return self.search_by_text(location_keyword, "location")
    
    def search_storages(self, keyword: str) -> List[Storage]:
        # Tìm kiếm storage theo keyword
        return self.search_by_text(keyword, "display_name", "location")
    
    def search_by_name(self, name: str) -> List[Storage]:
        # Tìm kiếm storage theo tên
        return self.search_by_text(name, "display_name")
    
    def change_manager(self, storage_id: str, new_manager: User) -> bool:
        # Thay đổi người quản lý kho
        storage = self.get_by_id(storage_id)
        if not storage:
            return False
        
        if new_manager.position != Position.MANAGER:
            raise ValueError("Chỉ User có position MANAGER mới có thể quản lý kho")
        
        if not new_manager.is_active:
            raise ValueError("Manager mới phải ở trạng thái active")
        
        storage._Storage__manager = new_manager
        return True
    
    def get_manager(self, storage_id: str) -> Optional[User]:
        # Lấy thông tin manager của kho
        storage = self.get_by_id(storage_id)
        if not storage:
            return None
        return storage.manager
    
    def update_storage(self, storage_id: str, **kwargs) -> Optional[Storage]:
        # Cập nhật thông tin storage
        storage = self.get_by_id(storage_id)
        if not storage:
            return None
        
        if "manager" in kwargs:
            del kwargs["manager"]
        
        return self.update(storage_id, **kwargs)
    
    def delete_storage(self, storage_id: str) -> bool:
        # Xóa storage
        return self.delete(storage_id)
    
    def get_statistics(self) -> dict:
        # Lấy thống kê về storages
        manager_ids = set(s.manager_id for s in self._items)
        
        manager_counts = {}
        for storage in self._items:
            manager_id = storage.manager_id
            if manager_id not in manager_counts:
                manager_counts[manager_id] = 0
            manager_counts[manager_id] += 1
        
        max_storages = max(manager_counts.values()) if manager_counts else 0
        
        return {
            "total": self.count(),
            "unique_managers": len(manager_ids),
            "max_storages_per_manager": max_storages
        }