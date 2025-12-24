# Managers package cho hệ thống quản lý kho hàng thiết bị nội thất

# Base manager
from .base_manager import BaseManager

# Core entity managers
from .user_manager import UserManager
from .supplier_manager import SupplierManager
from .storage_manager import StorageManager
from .category_manager import CategoryManager
from .calculation_unit_manager import CalculationUnitManager
from .product_manager import ProductManager

# Inventory manager
from .inventory_manager import InventoryManager, InsufficientStockError

# Transaction managers
from .import_manager import ImportManager
from .export_manager import ExportManager
from .transfer_manager import TransferManager


# Version info
__version__ = "1.0.0"
__author__ = "Curtis"


# Public API
__all__ = [
    # Base
    "BaseManager",
    
    # Core entity managers
    "UserManager",
    "SupplierManager",
    "StorageManager",
    "CategoryManager",
    "CalculationUnitManager",
    "ProductManager",
    
    # Inventory
    "InventoryManager",
    "InsufficientStockError",
    
    # Transactions
    "ImportManager",
    "ExportManager",
    "TransferManager",
]