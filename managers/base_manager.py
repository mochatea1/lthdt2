from typing import List, Optional, Any
from datetime import datetime


class BaseManager:
    # Base Manager cung cấp CRUD operations cơ bản
    
    def __init__(self):
        self._items: List[Any] = []
    
    def add(self, item: Any) -> Any:
        # Thêm item vào danh sách
        if self.get_by_id(item.id):
            raise ValueError(f"Item với ID '{item.id}' đã tồn tại")
        self._items.append(item)
        return item
    
    def get_by_id(self, id: str) -> Optional[Any]:
        # Tìm item theo ID
        id_lower = id.lower()
        for item in self._items:
            if item.id.lower() == id_lower:
                return item
        return None
    
    def get_all(self) -> List[Any]:
        # Lấy tất cả items
        return self._items.copy()
    
    def update(self, id: str, **kwargs) -> Optional[Any]:
        # Cập nhật item theo ID
        item = self.get_by_id(id)
        if not item:
            return None
        
        for key, value in kwargs.items():
            if hasattr(item, key):
                setattr(item, key, value)
        
        return item
    
    def delete(self, id: str) -> bool:
        # Xóa item theo ID
        item = self.get_by_id(id)
        if not item:
            return False
        self._items.remove(item)
        return True
    
    def count(self) -> int:
        # Đếm số lượng items
        return len(self._items)
    
    def exists(self, id: str) -> bool:
        # Kiểm tra item có tồn tại không
        return self.get_by_id(id) is not None
    
    def search_by_text(self, keyword: str, *fields) -> List[Any]:
        # Tìm kiếm văn bản trong nhiều fields
        if not keyword:
            return []
        
        keyword_lower = keyword.lower()
        results = []
        
        for item in self._items:
            found = False
            for field in fields:
                if hasattr(item, field):
                    value = getattr(item, field)
                    if value is None:
                        continue
                    
                    value_str = str(value).lower()
                    if keyword_lower in value_str:
                        found = True
                        break
            
            if found:
                results.append(item)
        
        return results
    
    def filter_by_attribute(self, **criteria) -> List[Any]:
        # Tìm kiếm items theo attributes
        results = []
        for item in self._items:
            match = True
            for key, value in criteria.items():
                if not hasattr(item, key):
                    match = False
                    break
                if getattr(item, key) != value:
                    match = False
                    break
            if match:
                results.append(item)
        return results
    
    def search_by_date_range(self, field: str, 
                            start_date: Optional[datetime] = None,
                            end_date: Optional[datetime] = None) -> List[Any]:
        # Tìm kiếm theo khoảng thời gian
        results = []
        
        for item in self._items:
            if not hasattr(item, field):
                continue
            
            date_value = getattr(item, field)
            if date_value is None:
                continue
            
            if start_date is not None and date_value < start_date:
                continue
            
            if end_date is not None and date_value > end_date:
                continue
            
            results.append(item)
        
        return results
    
    def sort_by(self, field: str, reverse: bool = False) -> List[Any]:
        # Sắp xếp items theo field
        return sorted(
            self._items, 
            key=lambda item: getattr(item, field, ""),
            reverse=reverse
        )
    
    def clear(self):
        # Xóa tất cả items
        self._items.clear()
    
    def __len__(self) -> int:
        return len(self._items)
    
    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(items={len(self._items)})>"