from datetime import datetime


class Product:
    # Quản lý thông tin sản phẩm nội thất
    _id_counter = 0
    
    def __init__(self, display_name, calculation_unit, supplier, specification, 
                 category, note="", id=None):
        if id is None:
            Product._id_counter += 1
            id = f"P{Product._id_counter:05d}"
        
        self.__id = id
        self.display_name = display_name
        self.__calculation_unit = calculation_unit
        self.__supplier = supplier
        self.specification = specification
        self.__category = category
        self.note = note
        self.created_at = datetime.now()
    
    @property
    def id(self):
        return self.__id
    
    @property
    def calculation_unit(self):
        return self.__calculation_unit
    
    @property
    def calculation_unit_id(self):
        return self.__calculation_unit.id
    
    @property
    def supplier(self):
        return self.__supplier
    
    @property
    def supplier_id(self):
        return self.__supplier.id
    
    @property
    def category(self):
        return self.__category
    
    @property
    def category_id(self):
        return self.__category.id