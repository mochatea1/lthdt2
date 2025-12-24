from datetime import datetime


class Representative:
    # Người đại diện nhà cung cấp
    
    def __init__(self, name, phone, email, is_primary=False):
        self.name = name
        self.phone = phone
        self.email = email
        self.is_primary = is_primary


class Supplier:
    # Nhà cung cấp
    _id_counter = 0
    
    def __init__(self, company_name, address, representatives=None, note="", id=None):
        if id is None:
            Supplier._id_counter += 1
            id = f"S{Supplier._id_counter:05d}"
        
        self.__id = id
        self.company_name = company_name
        self.address = address
        self.representatives = representatives if representatives else []
        self.note = note
        self.created_at = datetime.now()
    
    @property
    def id(self):
        return self.__id