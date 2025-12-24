from datetime import datetime


class Storage:
    # Quản lý thông tin kho hàng
    _id_counter = 0
    
    def __init__(self, display_name, location, manager, note="", id=None):
        if id is None:
            Storage._id_counter += 1
            id = f"ST{Storage._id_counter:05d}"
        
        self.__id = id
        self.display_name = display_name
        self.location = location
        self.__manager = manager
        self.note = note
        self.created_at = datetime.now()
    
    @property
    def id(self):
        return self.__id
    
    @property
    def manager(self):
        return self.__manager
    
    @property
    def manager_id(self):
        return self.__manager.id