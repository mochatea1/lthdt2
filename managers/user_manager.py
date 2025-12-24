from typing import List, Optional
from .base_manager import BaseManager
from models import User, Position
from utils.validators import is_valid_phone, is_not_empty


class UserManager(BaseManager):
    # Manager quản lý người dùng
    
    def create_user(self, username: str, password: str, display_name: str,
                    phone: str, email: str, position: Position) -> User:
        # Tạo user mới
        if not is_not_empty(username):
            raise ValueError("Tên đăng nhập không được để trống")
        
        if not is_not_empty(password):
            raise ValueError("Mật khẩu không được để trống")
        
        if len(password) < 6:
            raise ValueError("Mật khẩu phải có ít nhất 6 ký tự")
        
        if not is_not_empty(display_name):
            raise ValueError("Tên hiển thị không được để trống")
        
        if not is_not_empty(phone):
            raise ValueError("Số điện thoại không được để trống")
        
        if not is_valid_phone(phone):
            raise ValueError("Số điện thoại phải là 10 chữ số")
        
        if not is_not_empty(email):
            raise ValueError("Email không được để trống")
        
        user = User(
            username=username.strip(),
            password=password,
            display_name=display_name.strip(),
            phone=phone.strip(),
            email=email.strip(),
            position=position
        )
        
        return self.add(user)
    
    def get_by_username(self, username: str) -> Optional[User]:
        # Tìm user theo username
        username_lower = username.lower()
        for user in self._items:
            if user.username.lower() == username_lower:
                return user
        return None
    
    def get_by_email(self, email: str) -> Optional[User]:
        # Tìm user theo email
        email_lower = email.lower()
        for user in self._items:
            if user.email.lower() == email_lower:
                return user
        return None
    
    def get_by_position(self, position: Position) -> List[User]:
        # Lấy danh sách user theo chức vụ
        return self.filter_by_attribute(position=position)
    
    def get_active_users(self) -> List[User]:
        # Lấy danh sách user đang active
        return self.filter_by_attribute(is_active=True)
    
    def get_inactive_users(self) -> List[User]:
        # Lấy danh sách user đã bị vô hiệu hóa
        return self.filter_by_attribute(is_active=False)
    
    def search_users(self, keyword: str) -> List[User]:
        # Tìm kiếm user theo keyword
        return self.search_by_text(keyword, "username", "display_name", "email", "phone")
    
    def search_by_username(self, username: str) -> List[User]:
        # Tìm kiếm user theo username
        return self.search_by_text(username, "username")
    
    def search_by_phone(self, phone: str) -> List[User]:
        # Tìm kiếm user theo số điện thoại
        return self.search_by_text(phone, "phone")
    
    def login(self, username: str, password: str) -> Optional[User]:
        # Đăng nhập hệ thống
        user = self.get_by_username(username)
        
        if not user:
            return None
        
        if not user.is_active:
            return None
        
        if not user.verify_password(password):
            return None
        
        return user
    
    def update_user(self, user_id: str, **kwargs) -> Optional[User]:
        # Cập nhật thông tin user
        user = self.get_by_id(user_id)
        if not user:
            return None
        
        if "phone" in kwargs:
            new_phone = kwargs["phone"]
            if not is_valid_phone(new_phone):
                raise ValueError("Số điện thoại phải là 10 chữ số")
        
        return self.update(user_id, **kwargs)
    
    def change_password(self, user_id: str, old_password: str, new_password: str) -> bool:
        # Đổi mật khẩu
        user = self.get_by_id(user_id)
        if not user:
            return False
        
        if not user.verify_password(old_password):
            return False
        
        user._User__password = f"hashed_{new_password}"
        return True
    
    def activate_user(self, user_id: str) -> bool:
        # Kích hoạt user
        user = self.get_by_id(user_id)
        if not user:
            return False
        
        user.is_active = True
        return True
    
    def deactivate_user(self, user_id: str) -> bool:
        # Vô hiệu hóa user
        user = self.get_by_id(user_id)
        if not user:
            return False
        
        user.is_active = False
        return True
    
    def delete_user(self, user_id: str) -> bool:
        # Xóa user
        return self.delete(user_id)
    
    def get_statistics(self) -> dict:
        # Lấy thống kê về users
        return {
            "total": self.count(),
            "active": len(self.get_active_users()),
            "inactive": len(self.get_inactive_users()),
            "managers": len(self.get_by_position(Position.MANAGER)),
            "staff": len(self.get_by_position(Position.STAFF))
        }