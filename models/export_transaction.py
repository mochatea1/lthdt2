from datetime import datetime
from .enums import TransactionStatus


class ExportDetail:
    # Chi tiết phiếu xuất
    _id_counter = 0
    
    def __init__(self, export_id, product, quantity, unit_price, discount=0, note="", id=None):
        if id is None:
            ExportDetail._id_counter += 1
            id = f"EXPD{ExportDetail._id_counter:06d}"
        
        self.__id = id
        self.__export_id = export_id
        self.__product = product
        self.quantity = quantity
        self.unit_price = unit_price
        self.discount = discount
        self.note = note
    
    @property
    def id(self):
        return self.__id
    
    @property
    def export_id(self):
        return self.__export_id
    
    @property
    def product(self):
        return self.__product
    
    @property
    def product_id(self):
        return self.__product.id


class Export:
    # Phiếu xuất hàng
    _id_counter = 0
    
    def __init__(self, supplier, representative, storage, delivery_address, 
                 created_by, export_date=None, status=TransactionStatus.PENDING, 
                 note="", id=None):
        if id is None:
            Export._id_counter += 1
            id = f"EXP{Export._id_counter:05d}"
        
        # Validate representative thuộc supplier
        if representative not in supplier.representatives:
            raise ValueError(f"Representative không thuộc supplier")
        
        self.__id = id
        self.__supplier = supplier
        self.__representative = representative
        self.__storage = storage
        self.__created_by = created_by
        self.export_date = export_date if export_date else datetime.now()
        self.status = status
        self.delivery_address = delivery_address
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
    def representative(self):
        return self.__representative
    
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