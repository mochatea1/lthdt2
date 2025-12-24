from typing import List, Optional
from .base_manager import BaseManager
from models import CalculationUnit
from utils.validators import is_not_empty


class CalculationUnitManager(BaseManager):
    # Manager quản lý đơn vị tính
    
    def create_calculation_unit(self, display_name: str, description: str = "") -> CalculationUnit:
        # Tạo đơn vị tính mới
        if not is_not_empty(display_name):
            raise ValueError("Tên đơn vị tính không được để trống")
        
        unit = CalculationUnit(
            display_name=display_name.strip(),
            description=description.strip()
        )
        
        return self.add(unit)
    
    def get_by_name(self, display_name: str) -> Optional[CalculationUnit]:
        # Tìm đơn vị tính theo tên
        name_lower = display_name.lower()
        for unit in self._items:
            if unit.display_name.lower() == name_lower:
                return unit
        return None
    
    def search_calculation_units(self, keyword: str) -> List[CalculationUnit]:
        # Tìm kiếm đơn vị tính theo keyword
        return self.search_by_text(keyword, "display_name", "description")
    
    def search_by_name(self, name: str) -> List[CalculationUnit]:
        # Tìm kiếm đơn vị tính theo tên
        return self.search_by_text(name, "display_name")
    
    def update_calculation_unit(self, unit_id: str, **kwargs) -> Optional[CalculationUnit]:
        # Cập nhật thông tin đơn vị tính
        return self.update(unit_id, **kwargs)
    
    def delete_calculation_unit(self, unit_id: str) -> bool:
        # Xóa đơn vị tính
        return self.delete(unit_id)
    
    def get_statistics(self) -> dict:
        # Lấy thống kê về đơn vị tính
        return {
            "total": self.count()
        }