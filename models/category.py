from datetime import datetime


class Category:
    # Danh mục sản phẩm
    _id_counter = 0
    
    def __init__(self, display_name, description="", id=None):
        if id is None:
            Category._id_counter += 1
            id = f"CAT{Category._id_counter:05d}"
        
        self.__id = id
        self.display_name = display_name
        self.description = description
        self.created_at = datetime.now()
    
    @property
    def id(self):
        return self.__id
    
    def __str__(self):
        return f"{self.id}: {self.display_name}"
    
    def __repr__(self):
        return f"<Category('{self.id}', '{self.display_name}')>"