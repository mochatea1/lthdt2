from typing import List, Optional
from .base_manager import BaseManager
from models import Category
from utils.validators import is_not_empty


class CategoryManager(BaseManager):
    # Manager quản lý danh mục sản phẩm
    
    def create_category(self, display_name: str, description: str = "") -> Category:
        # Tạo category mới
        if not is_not_empty(display_name):
            raise ValueError("Tên danh mục không được để trống")
        
        category = Category(
            display_name=display_name.strip(),
            description=description.strip()
        )
        
        return self.add(category)
    
    def get_by_name(self, display_name: str) -> Optional[Category]:
        # Tìm category theo tên
        name_lower = display_name.lower()
        for cat in self._items:
            if cat.display_name.lower() == name_lower:
                return cat
        return None
    
    def search_categories(self, keyword: str) -> List[Category]:
        # Tìm kiếm category theo keyword
        return self.search_by_text(keyword, "display_name", "description")
    
    def search_by_name(self, name: str) -> List[Category]:
        # Tìm kiếm category theo tên
        return self.search_by_text(name, "display_name")
    
    def update_category(self, category_id: str, **kwargs) -> Optional[Category]:
        # Cập nhật thông tin category
        return self.update(category_id, **kwargs)
    
    def delete_category(self, category_id: str) -> bool:
        # Xóa category
        return self.delete(category_id)