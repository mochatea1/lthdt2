from typing import List, Optional
from .base_manager import BaseManager
from models import Product, Category, Supplier, CalculationUnit
from utils.validators import is_not_empty


class ProductManager(BaseManager):
    # Manager quản lý sản phẩm nội thất
    
    def create_product(self, display_name: str, calculation_unit: CalculationUnit,
                      supplier: Supplier, specification: str,
                      category: Category, note: str = "") -> Product:
        # Tạo sản phẩm mới
        if not is_not_empty(display_name):
            raise ValueError("Tên sản phẩm không được để trống")
        
        if not is_not_empty(specification):
            raise ValueError("Quy cách sản phẩm không được để trống")
        
        product = Product(
            display_name=display_name.strip(),
            calculation_unit=calculation_unit,
            supplier=supplier,
            specification=specification.strip(),
            category=category,
            note=note.strip()
        )
        
        return self.add(product)
    
    def get_by_category(self, category_id: str) -> List[Product]:
        # Lấy sản phẩm theo category
        return [p for p in self._items if p.category_id == category_id]
    
    def get_by_supplier(self, supplier_id: str) -> List[Product]:
        # Lấy sản phẩm theo nhà cung cấp
        return [p for p in self._items if p.supplier_id == supplier_id]
    
    def get_by_calculation_unit(self, unit_id: str) -> List[Product]:
        # Lấy sản phẩm theo đơn vị tính
        return [p for p in self._items if p.calculation_unit_id == unit_id]
    
    def search_products(self, keyword: str) -> List[Product]:
        # Tìm kiếm sản phẩm theo keyword
        return self.search_by_text(keyword, "display_name", "specification", "note")
    
    def search_by_name(self, name: str) -> List[Product]:
        # Tìm kiếm sản phẩm theo tên
        return self.search_by_text(name, "display_name")
    
    def search_by_specification(self, spec: str) -> List[Product]:
        # Tìm kiếm sản phẩm theo quy cách
        return self.search_by_text(spec, "specification")
    
    def filter_products(self, 
                       category_ids: Optional[List[str]] = None,
                       supplier_ids: Optional[List[str]] = None,
                       unit_ids: Optional[List[str]] = None,
                       keyword: Optional[str] = None) -> List[Product]:
        # Lọc sản phẩm theo nhiều tiêu chí
        results = self._items.copy()
        
        if category_ids:
            results = [p for p in results if p.category_id in category_ids]
        
        if supplier_ids:
            results = [p for p in results if p.supplier_id in supplier_ids]
        
        if unit_ids:
            results = [p for p in results if p.calculation_unit_id in unit_ids]
        
        if keyword:
            keyword_lower = keyword.lower()
            results = [p for p in results if (
                keyword_lower in p.display_name.lower() or
                keyword_lower in p.specification.lower() or
                keyword_lower in (p.note or "").lower()
            )]
        
        return results
    
    def update_product(self, product_id: str, **kwargs) -> Optional[Product]:
        # Cập nhật thông tin sản phẩm
        return self.update(product_id, **kwargs)
    
    def change_category(self, product_id: str, new_category: Category) -> bool:
        # Thay đổi category của sản phẩm
        product = self.get_by_id(product_id)
        if not product:
            return False
        
        product._Product__category = new_category
        return True
    
    def change_supplier(self, product_id: str, new_supplier: Supplier) -> bool:
        # Thay đổi nhà cung cấp của sản phẩm
        product = self.get_by_id(product_id)
        if not product:
            return False
        
        product._Product__supplier = new_supplier
        return True
    
    def change_calculation_unit(self, product_id: str, 
                               new_unit: CalculationUnit) -> bool:
        # Thay đổi đơn vị tính của sản phẩm
        product = self.get_by_id(product_id)
        if not product:
            return False
        
        product._Product__calculation_unit = new_unit
        return True
    
    def delete_product(self, product_id: str) -> bool:
        # Xóa sản phẩm
        return self.delete(product_id)
    
    def get_statistics(self) -> dict:
        # Lấy thống kê về sản phẩm
        category_counts = {}
        for product in self._items:
            cat_id = product.category_id
            if cat_id not in category_counts:
                category_counts[cat_id] = 0
            category_counts[cat_id] += 1
        
        supplier_counts = {}
        for product in self._items:
            sup_id = product.supplier_id
            if sup_id not in supplier_counts:
                supplier_counts[sup_id] = 0
            supplier_counts[sup_id] += 1
        
        return {
            "total": self.count(),
            "categories_count": len(category_counts),
            "suppliers_count": len(supplier_counts)
        }