from datetime import datetime
from .enums import Position


class User:
    # Quản lý thông tin người dùng
    _id_counter = 0
    
    def __init__(self, username, password, display_name, phone, email, position, id=None):
        if id is None:
            User._id_counter += 1
            id = f"U{User._id_counter:06d}"
        
        self.__id = id
        self.username = username
        self.__password = f"hashed_{password}"  
        self.display_name = display_name
        self.phone = phone
        self.email = email
        self.position = position
        self.is_active = True
        self.created_at = datetime.now()

    @property
    def id(self):
        return self.__id
    
    def verify_password(self, password: str) -> bool:
        # Kiểm tra mật khẩu
        return self.__password == f"hashed_{password}"