from datetime import datetime
from .enums import TransactionStatus


class ImportDetail:
    # Chi tiết phiếu nhập
    _id_counter = 0
    
    def __init__(self, import_id, product, quantity, unit_price, note="", id=None):
        if id is None:
            ImportDetail._id_counter += 1
            id = f"IMPD{ImportDetail._id_counter:06d}"
        
        self.__id = id
        self.__import_id = import_id
        self.__product = product
        self.quantity = quantity
        self.unit_price = unit_price
        self.note = note
    
    @property
    def id(self):
        return self.__id
    
    @property
    def import_id(self):
        return self.__import_id
    
    @property
    def product(self):
        return self.__product
    
    @property
    def product_id(self):
        return self.__product.id


class Import:
    # Phiếu nhập hàng
    _id_counter = 0
    
    def __init__(self, supplier, storage, created_by, import_date=None, 
                 status=TransactionStatus.PENDING, note="", id=None):
        if id is None:
            Import._id_counter += 1
            id = f"IMP{Import._id_counter:05d}"
        
        self.__id = id
        self.__supplier = supplier
        self.__storage = storage
        self.__created_by = created_by
        self.import_date = import_date if import_date else datetime.now()
        self.status = status
        self.details = []
        self.note = note
        self.created_at = datetime.now()
        self.__approved_by = None
        self.approved_at = None
    
    @property
    def id(self):
        return self.__id
    
    @property
    def supplier(self):
        return self.__supplier
    
    @property
    def supplier_id(self):
        return self.__supplier.id
    
    @property
    def storage(self):
        return self.__storage
    
    @property
    def storage_id(self):
        return self.__storage.id
    
    @property
    def created_by(self):
        return self.__created_by
    
    @property
    def created_by_id(self):
        return self.__created_by.id
    
    @property
    def approved_by(self):
        return self.__approved_by
    
    @property
    def approved_by_id(self):
        return self.__approved_by.id if self.__approved_by else None