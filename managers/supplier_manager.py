from typing import List, Optional
from .base_manager import BaseManager
from models import Supplier, Representative
from utils.validators import is_valid_phone, is_not_empty


class SupplierManager(BaseManager):
    # Manager quản lý nhà cung cấp
    
    def create_supplier(self, company_name: str, address: str,
                       representatives: Optional[List[Representative]] = None,
                       note: str = "") -> Supplier:
        # Tạo supplier mới
        if not is_not_empty(company_name):
            raise ValueError("Tên công ty không được để trống")
        
        if not is_not_empty(address):
            raise ValueError("Địa chỉ không được để trống")
        
        supplier = Supplier(
            company_name=company_name.strip(),
            address=address.strip(),
            representatives=representatives if representatives else [],
            note=note.strip()
        )
        
        return self.add(supplier)
    
    def create_representative(self, name: str, phone: str, email: str,
                            is_primary: bool = False) -> Representative:
        # Tạo Representative riêng lẻ
        if not is_not_empty(name):
            raise ValueError("Tên người đại diện không được để trống")
        
        if not is_not_empty(phone):
            raise ValueError("Số điện thoại không được để trống")
        
        if not is_valid_phone(phone):
            raise ValueError("Số điện thoại phải là 10 chữ số")
        
        if not is_not_empty(email):
            raise ValueError("Email không được để trống")
        
        return Representative(
            name=name.strip(),
            phone=phone.strip(),
            email=email.strip(),
            is_primary=is_primary
        )
    
    def get_by_company_name(self, company_name: str) -> Optional[Supplier]:
        # Tìm supplier theo tên công ty
        company_name_lower = company_name.lower()
        for supplier in self._items:
            if supplier.company_name.lower() == company_name_lower:
                return supplier
        return None
    
    def search_suppliers(self, keyword: str) -> List[Supplier]:
        # Tìm kiếm supplier theo keyword
        return self.search_by_text(keyword, "company_name", "address")
    
    def search_by_company_name(self, name: str) -> List[Supplier]:
        # Tìm kiếm supplier theo tên công ty
        return self.search_by_text(name, "company_name")
    
    def search_by_representative(self, keyword: str) -> List[Supplier]:
        # Tìm supplier theo thông tin người đại diện
        keyword_lower = keyword.lower()
        results = []
        
        for supplier in self._items:
            found = False
            for rep in supplier.representatives:
                if (keyword_lower in rep.name.lower() or
                    keyword_lower in rep.phone.lower() or
                    keyword_lower in rep.email.lower()):
                    found = True
                    break
            
            if found:
                results.append(supplier)
        
        return results
    
    def add_representative_to_supplier(self, supplier_id: str, 
                                      representative: Representative) -> bool:
        # Thêm người đại diện vào supplier
        supplier = self.get_by_id(supplier_id)
        if not supplier:
            return False
        
        if representative.is_primary:
            for rep in supplier.representatives:
                rep.is_primary = False
        
        supplier.representatives.append(representative)
        return True
    
    def remove_representative_from_supplier(self, supplier_id: str, 
                                           representative_name: str) -> bool:
        # Xóa người đại diện khỏi supplier
        supplier = self.get_by_id(supplier_id)
        if not supplier:
            return False
        
        for rep in supplier.representatives:
            if rep.name == representative_name:
                supplier.representatives.remove(rep)
                return True
        
        return False
    
    def get_representatives(self, supplier_id: str) -> Optional[List[Representative]]:
        # Lấy danh sách người đại diện của supplier
        supplier = self.get_by_id(supplier_id)
        if not supplier:
            return None
        return supplier.representatives.copy()
    
    def get_primary_representative(self, supplier_id: str) -> Optional[Representative]:
        # Lấy người đại diện chính của supplier
        supplier = self.get_by_id(supplier_id)
        if not supplier:
            return None
        
        for rep in supplier.representatives:
            if rep.is_primary:
                return rep
        
        return supplier.representatives[0] if supplier.representatives else None
    
    def set_primary_representative(self, supplier_id: str, 
                                   representative_name: str) -> bool:
        # Đặt người đại diện làm chính
        supplier = self.get_by_id(supplier_id)
        if not supplier:
            return False
        
        target_rep = None
        for rep in supplier.representatives:
            if rep.name == representative_name:
                target_rep = rep
                break
        
        if not target_rep:
            return False
        
        for rep in supplier.representatives:
            rep.is_primary = False
        
        target_rep.is_primary = True
        return True
    
    def update_supplier(self, supplier_id: str, **kwargs) -> Optional[Supplier]:
        # Cập nhật thông tin supplier
        return self.update(supplier_id, **kwargs)
    
    def delete_supplier(self, supplier_id: str) -> bool:
        # Xóa supplier
        return self.delete(supplier_id)
    
    def get_statistics(self) -> dict:
        # Lấy thống kê về suppliers
        with_reps = sum(1 for s in self._items if s.representatives)
        without_reps = self.count() - with_reps
        total_reps = sum(len(s.representatives) for s in self._items)
        
        return {
            "total": self.count(),
            "with_representatives": with_reps,
            "without_representatives": without_reps,
            "total_representatives": total_reps
        }