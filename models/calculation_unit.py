from datetime import datetime

class CalculationUnit:
    # Đơn vị tính (Cái, Bộ, kg, m²...)
    _id_counter = 0
    
    def __init__(self, display_name, description="", id=None):
        # Tự động tạo ID nếu không truyền vào
        if id is None:
            CalculationUnit._id_counter += 1
            id = f"C{CalculationUnit._id_counter:06d}"
        
        self.__id = id  # Private, chỉ đọc qua property
        self.display_name = display_name
        self.description = description
        self.created_at = datetime.now()
    
    @property
    def id(self):
        return self.__id
    
    def __str__(self):
        return f"{self.id}: {self.display_name}"
    
    def __repr__(self):
        return f"<CalculationUnit('{self.id}')>"