from datetime import datetime
from .enums import TransactionStatus


class TransferDetail:
    # Chi tiết phiếu chuyển kho
    _id_counter = 0
    
    def __init__(self, transfer_id, product, quantity, note="", id=None):
        if id is None:
            TransferDetail._id_counter += 1
            id = f"TRFD{TransferDetail._id_counter:06d}"
        
        self.__id = id
        self.__transfer_id = transfer_id
        self.__product = product
        self.quantity = quantity
        self.note = note
    
    @property
    def id(self):
        return self.__id
    
    @property
    def transfer_id(self):
        return self.__transfer_id
    
    @property
    def product(self):
        return self.__product
    
    @property
    def product_id(self):
        return self.__product.id


class Transfer:
    """Phiếu chuyển kho"""
    _id_counter = 0
    
    def __init__(self, from_storage, to_storage, created_by, transfer_date=None,
                 status=TransactionStatus.PENDING, note="", id=None):
        if id is None:
            Transfer._id_counter += 1
            id = f"TRF{Transfer._id_counter:05d}"
        
        # Validate không chuyển cùng 1 kho
        if from_storage.id == to_storage.id:
            raise ValueError("Không thể chuyển hàng trong cùng một kho")
        
        self.__id = id
        self.__from_storage = from_storage
        self.__to_storage = to_storage
        self.__created_by = created_by
        self.transfer_date = transfer_date if transfer_date else datetime.now()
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
    def from_storage(self):
        return self.__from_storage
    
    @property
    def from_storage_id(self):
        return self.__from_storage.id
    
    @property
    def to_storage(self):
        return self.__to_storage
    
    @property
    def to_storage_id(self):
        return self.__to_storage.id
    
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