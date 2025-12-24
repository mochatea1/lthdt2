from datetime import datetime


class Inventory:
    # Quản lý tồn kho sản phẩm trong từng kho
    _id_counter = 0
    
    def __init__(self, product, storage, quantity=0, minimum_stock=None, note="", id=None):
        if id is None:
            Inventory._id_counter += 1
            id = f"INV{Inventory._id_counter:06d}"
        
        self.__id = id
        self.__product = product
        self.__storage = storage
        self.quantity = quantity
        self.minimum_stock = minimum_stock
        self.note = note
        self.last_updated = datetime.now()
    
    @property
    def id(self):
        return self.__id
    
    @property
    def product(self):
        return self.__product
    
    @property
    def product_id(self):
        return self.__product.id
    
    @property
    def storage(self):
        return self.__storage
    
    @property
    def storage_id(self):
        return self.__storage.id