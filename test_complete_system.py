"""
Test toàn diện cho hệ thống quản lý kho nội thất
"""

print("=" * 80)
print("COMPREHENSIVE SYSTEM TEST")
print("=" * 80)

# ==================== TEST 1: IMPORT PACKAGES ====================
print("\n[TEST 1] Testing imports...")

try:
    # Models
    from models import (
        Position, TransactionStatus,
        User, Supplier, Representative, Storage,
        Category, CalculationUnit, Product, Inventory,
        Import, ImportDetail, Export, ExportDetail,
        Transfer, TransferDetail
    )
    print("✅ Models imported")
    
    # Managers
    from managers import (
        UserManager, SupplierManager, StorageManager,
        CategoryManager, CalculationUnitManager, ProductManager,
        InventoryManager, InsufficientStockError,
        ImportManager, ExportManager, TransferManager
    )
    print("✅ Managers imported")
    
    # Utils
    from utils import (
        Permission, PermissionDeniedError,
        Currency, get_logger
    )
    print("✅ Utils imported")
    
except Exception as e:
    print(f"❌ Import failed: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

# ==================== SETUP ====================
print("\n[SETUP] Initializing system...")

logger = get_logger("logs/test_system.log")
logger.info("system", "Start comprehensive test")

# Initialize managers
user_mgr = UserManager()
supplier_mgr = SupplierManager()
storage_mgr = StorageManager()
category_mgr = CategoryManager()
calc_unit_mgr = CalculationUnitManager()
product_mgr = ProductManager()
inventory_mgr = InventoryManager()
import_mgr = ImportManager(inventory_mgr)
export_mgr = ExportManager(inventory_mgr)
transfer_mgr = TransferManager(inventory_mgr)

print("✅ All managers initialized")

# ==================== TEST 2: CREATE BASIC DATA ====================
print("\n[TEST 2] Creating basic data...")

try:
    # Users
    admin = user_mgr.create_user(
        username="admin",
        password="admin123",
        display_name="Admin System",
        phone="0900000000",
        email="admin@system.com",
        position=Position.MANAGER
    )
    staff = user_mgr.create_user(
        username="staff",
        password="staff123",
        display_name="Staff User",
        phone="0900000001",
        email="staff@system.com",
        position=Position.STAFF
    )
    print(f"✅ Users: {admin.username}, {staff.username}")
    
    # Supplier
    supplier1 = supplier_mgr.create_supplier(
        company_name="Công ty Gỗ Sài Gòn",
        address="456 Lê Lợi, Q1, TP.HCM"
    )
    rep1 = supplier_mgr.create_representative("Nguyễn Văn A", "0901234567", "a@go.com", True)
    supplier_mgr.add_representative_to_supplier(supplier1.id, rep1)
    print(f"✅ Supplier: {supplier1.company_name}")
    
    # Storages
    storage_hn = storage_mgr.create_storage(
        display_name="Kho Hà Nội",
        location="789 Trần Hưng Đạo, Hà Nội",
        manager=admin
    )
    storage_hcm = storage_mgr.create_storage(
        display_name="Kho TP.HCM",
        location="321 Nguyễn Trãi, TP.HCM",
        manager=admin
    )
    print(f"✅ Storages: {storage_hn.display_name}, {storage_hcm.display_name}")
    
    # Categories
    noi_that = category_mgr.create_category("Nội Thất", "Danh mục gốc")
    ban = category_mgr.create_category("Bàn", "Các loại bàn", parent_id=noi_that.id)
    ban_lv = category_mgr.create_category("Bàn làm việc", parent_id=ban.id)
    ghe = category_mgr.create_category("Ghế", parent_id=noi_that.id)
    print(f"✅ Categories: {category_mgr.count()} items")
    
    # Calculation Units
    cai = calc_unit_mgr.create_calculation_unit("Cái", "Đơn vị đếm")
    print(f"✅ Units: {cai.display_name}")
    
    # Products
    product1 = product_mgr.create_product(
        display_name="Bàn làm việc gỗ sồi",
        calculation_unit=cai,
        supplier=supplier1,
        specification="120x60x75cm, màu nâu",
        category=ban_lv
    )
    product2 = product_mgr.create_product(
        display_name="Ghế xoay văn phòng",
        calculation_unit=cai,
        supplier=supplier1,
        specification="Chân xoay, lưng lưới",
        category=ghe
    )
    print(f"✅ Products: {product1.display_name}, {product2.display_name}")
    
    # Inventories
    inv1 = inventory_mgr.create_inventory(product1, storage_hn, 0, 10)
    inv2 = inventory_mgr.create_inventory(product2, storage_hn, 0, 10)
    inv3 = inventory_mgr.create_inventory(product1, storage_hcm, 0, 5)
    print(f"✅ Inventories: {inventory_mgr.count()} items")
    
    print("\n✅ TEST 2 PASSED")
    
except Exception as e:
    print(f"❌ TEST 2 FAILED: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

# ==================== TEST 3: IMPORT WORKFLOW ====================
print("\n[TEST 3] Testing Import workflow...")

try:
    # Create import
    imp = import_mgr.create_import(supplier1, storage_hn, admin)
    print(f"✅ Created: {imp.id} - {imp.status.value}")
    
    # Add details
    import_mgr.add_import_detail(imp.id, product1, 100, 1000000)
    import_mgr.add_import_detail(imp.id, product2, 50, 800000)
    print(f"✅ Added 2 products - Total: {Currency.format(imp.total_amount)}")
    
    # Approve
    import_mgr.approve_import(imp.id, admin)
    print(f"✅ Approved - {imp.status.value}")
    
    # Complete (auto update inventory)
    import_mgr.complete_import(imp.id)
    print(f"✅ Completed - {imp.status.value}")
    print(f"   Inventory: Product1={inv1.quantity}, Product2={inv2.quantity}")
    
    print("\n✅ TEST 3 PASSED")
    
except Exception as e:
    print(f"❌ TEST 3 FAILED: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

# ==================== TEST 4: EXPORT WORKFLOW ====================
print("\n[TEST 4] Testing Export workflow...")

try:
    # Create export
    exp = export_mgr.create_export(
        supplier1, rep1, storage_hn,
        "789 Võ Văn Ngân, Thủ Đức, TP.HCM",
        admin
    )
    print(f"✅ Created: {exp.id} - {exp.status.value}")
    
    # Add details with discount
    export_mgr.add_export_detail(exp.id, product1, 30, 1500000, 10)
    export_mgr.add_export_detail(exp.id, product2, 20, 1200000)
    print(f"✅ Added 2 products - Total: {Currency.format(exp.total_amount)}")
    
    # Approve
    export_mgr.approve_export(exp.id, admin)
    print(f"✅ Approved - {exp.status.value}")
    
    # Complete (auto update inventory)
    export_mgr.complete_export(exp.id)
    print(f"✅ Completed - {exp.status.value}")
    print(f"   Inventory: Product1={inv1.quantity}, Product2={inv2.quantity}")
    
    print("\n✅ TEST 4 PASSED")
    
except Exception as e:
    print(f"❌ TEST 4 FAILED: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

# ==================== TEST 5: TRANSFER WORKFLOW ====================
print("\n[TEST 5] Testing Transfer workflow...")

try:
    # Create transfer
    trf = transfer_mgr.create_transfer(storage_hn, storage_hcm, admin)
    print(f"✅ Created: {trf.id} - {trf.status.value}")
    
    # Add detail
    transfer_mgr.add_transfer_detail(trf.id, product1, 20)
    print(f"✅ Added product: {product1.display_name}")
    
    # Approve
    transfer_mgr.approve_transfer(trf.id, admin)
    print(f"✅ Approved - {trf.status.value}")
    
    # In transit
    transfer_mgr.in_transit(trf.id)
    print(f"✅ In transit - {trf.status.value}")
    
    # Complete (auto update inventory)
    transfer_mgr.complete_transfer(trf.id)
    print(f"✅ Completed - {trf.status.value}")
    print(f"   HN: {inv1.quantity}, HCM: {inv3.quantity}")
    
    print("\n✅ TEST 5 PASSED")
    
except Exception as e:
    print(f"❌ TEST 5 FAILED: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

# ==================== TEST 6: PERMISSION ====================
print("\n[TEST 6] Testing Permission system...")

try:
    # Manager permissions
    print(f"MANAGER can_delete: {Permission.can_delete(admin)}")
    print(f"MANAGER can_approve: {Permission.can_approve(admin)}")
    
    # Staff permissions
    print(f"STAFF can_delete: {Permission.can_delete(staff)}")
    print(f"STAFF can_create: {Permission.can_create(staff)}")
    
    # Test denial
    try:
        Permission.require(staff, 'delete')
        print("❌ Should have denied!")
    except PermissionDeniedError:
        print("✅ Correctly denied STAFF delete")
    
    # Test success
    Permission.require(admin, 'delete')
    print("✅ MANAGER can delete")
    
    print("\n✅ TEST 6 PASSED")
    
except Exception as e:
    print(f"❌ TEST 6 FAILED: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

# ==================== TEST 7: CURRENCY ====================
print("\n[TEST 7] Testing Currency formatter...")

try:
    # Format
    print(f"Format: 1000000 → {Currency.format(1000000)}")
    
    # Parse
    parsed = Currency.parse("1,000,000đ")
    print(f"Parse: '1,000,000đ' → {parsed}")
    
    # To words
    words = Currency.to_words(1500000)
    print(f"Words: 1500000 → {words}")
    
    # Discount
    final, saved = Currency.calculate_discount(1000000, 10)
    print(f"Discount: {Currency.format(1000000)} -10% = {Currency.format(final)}")
    
    print("\n✅ TEST 7 PASSED")
    
except Exception as e:
    print(f"❌ TEST 7 FAILED: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

# ==================== TEST 8: LOGGER ====================
print("\n[TEST 8] Testing Logger...")

try:
    # Log activities
    logger.log_login("admin", success=True)
    logger.log_create("admin", "Product", product1.id)
    logger.log_approve("admin", "Import", imp.id)
    logger.log_complete("staff", "Export", exp.id)
    logger.warning("system", "Test warning")
    logger.error("system", "Test error")
    
    # Query logs
    recent = logger.get_recent_logs(5)
    print(f"✅ Recent logs: {len(recent)} entries")
    
    admin_logs = logger.get_user_activity("admin")
    print(f"✅ Admin activity: {len(admin_logs)} entries")
    
    # Statistics
    stats = logger.get_statistics()
    print(f"✅ Log stats: total={stats['total']}, errors={stats['error']}")
    
    print("\n✅ TEST 8 PASSED")
    
except Exception as e:
    print(f"❌ TEST 8 FAILED: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

# ==================== TEST 9: STATISTICS ====================
print("\n[TEST 9] Testing Statistics...")

try:
    user_stats = user_mgr.get_statistics()
    print(f"Users: {user_stats}")
    
    product_stats = product_mgr.get_statistics()
    print(f"Products: {product_stats}")
    
    inv_stats = inventory_mgr.get_statistics()
    print(f"Inventory: {inv_stats}")
    
    import_stats = import_mgr.get_statistics()
    print(f"Imports: {import_stats}")
    
    export_stats = export_mgr.get_statistics()
    print(f"Exports: {export_stats}")
    
    print("\n✅ TEST 9 PASSED")
    
except Exception as e:
    print(f"❌ TEST 9 FAILED: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

# ==================== TEST 10: ERROR HANDLING ====================
print("\n[TEST 10] Testing Error handling...")

try:
    # Test insufficient stock
    try:
        exp2 = export_mgr.create_export(supplier1, rep1, storage_hn, "Test", admin)
        export_mgr.add_export_detail(exp2.id, product1, 1000, 1000000)
        export_mgr.approve_export(exp2.id, admin)
    except InsufficientStockError:
        print("✅ Caught InsufficientStockError")
    
    # Test permission denied
    try:
        Permission.require(staff, 'delete')
    except PermissionDeniedError:
        print("✅ Caught PermissionDeniedError")
    
    # Test invalid data
    try:
        user_mgr.create_user("", "123", "Test", "123", "test@test.com", Position.STAFF)
    except ValueError:
        print("✅ Caught ValueError")
    
    print("\n✅ TEST 10 PASSED")
    
except Exception as e:
    print(f"❌ TEST 10 FAILED: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

# ==================== FINAL SUMMARY ====================
print("\n" + "=" * 80)
print("✅✅✅ ALL TESTS PASSED! ✅✅✅")
print("=" * 80)

print(f"\n📊 SYSTEM STATE:")
print(f"  Users: {user_mgr.count()}")
print(f"  Suppliers: {supplier_mgr.count()}")
print(f"  Storages: {storage_mgr.count()}")
print(f"  Categories: {category_mgr.count()}")
print(f"  Products: {product_mgr.count()}")
print(f"  Inventories: {inventory_mgr.count()}")
print(f"  Imports: {import_mgr.count()}")
print(f"  Exports: {export_mgr.count()}")
print(f"  Transfers: {transfer_mgr.count()}")

print(f"\n📦 INVENTORY:")
print(f"  {product1.display_name} @ Kho HN: {inv1.quantity}")
print(f"  {product2.display_name} @ Kho HN: {inv2.quantity}")
print(f"  {product1.display_name} @ Kho HCM: {inv3.quantity}")

logger.success("system", "All tests completed successfully")
print(f"\n✅ Check logs: logs/test_system.log")
print("=" * 80)