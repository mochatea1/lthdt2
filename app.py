import sys
from pathlib import Path
from PyQt5 import QtWidgets, uic, QtCore
from db import get_conn, DB_PATH

from repositories.products_repo import ProductsRepo
from repositories.suppliers_repo import SuppliersRepo
from repositories.representatives_repo import RepresentativesRepo
from repositories.categories_repo import CategoriesRepo
from repositories.units_repo import UnitsRepo
from repositories.storages_repo import StoragesRepo
from repositories.inventory_repo import InventoryRepo
from repositories.import_repo import ImportRepo
from repositories.export_repo import ExportRepo
from repositories.transfer_repo import TransferRepo
from repositories.users_repo import UsersRepo
from repositories.log_repo import LogRepo

from dialogs.product_dialog import ProductDialog
from dialogs.supplier_dialog import SupplierDialog
from dialogs.representative_dialog import RepresentativeDialog
from dialogs.category_dialog import CategoryDialog
from dialogs.unit_dialog import UnitDialog
from dialogs.storage_dialog import StorageDialog
from dialogs.inventory_dialog import InventoryDialog
from dialogs.import_dialog import ImportDialog, ImportDetailDialog
from dialogs.export_dialog import ExportDialog, ExportDetailDialog
from dialogs.transfer_dialog import TransferDialog, TransferDetailDialog
from dialogs.user_dialog import UserDialog

try:
    from gui.effects_snippet import apply_effects
except ImportError:
    apply_effects = lambda *args, **kwargs: None

UI_PATH = Path("gui/main_window.ui")
QSS_PATH = Path("gui/styles.qss")
BULLETIN_PATH = Path("bulletin.txt")

def error(msg): QtWidgets.QMessageBox.critical(None, "Error", msg)

def require_manager(user):
    return user and user["position"] == "MANAGER"

class LoginDialog(QtWidgets.QDialog):
    def __init__(self, conn, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Đăng nhập")
        self.conn = conn
        layout = QtWidgets.QFormLayout(self)
        self.txtUser = QtWidgets.QLineEdit()
        self.txtPass = QtWidgets.QLineEdit(); self.txtPass.setEchoMode(QtWidgets.QLineEdit.Password)
        btns = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
        layout.addRow("Username", self.txtUser)
        layout.addRow("Password", self.txtPass)
        layout.addRow(btns)
        btns.accepted.connect(self.accept); btns.rejected.connect(self.reject)

    def get_user(self):
        cur = self.conn.cursor()
        u = cur.execute("SELECT * FROM users WHERE username=?", (self.txtUser.text().strip(),)).fetchone()
        if not u: return None
        if u["password"] != f"hashed_{self.txtPass.text().strip()}": return None
        if u["is_active"] != 1: return None
        return u

class MainWindow(QtWidgets.QMainWindow):
    def __init__(self, current_user):
        super().__init__()
        uic.loadUi(str(UI_PATH), self)
        if QSS_PATH.exists():
            self.setStyleSheet(QSS_PATH.read_text(encoding="utf-8"))
        apply_effects(self)

        # Tab scroll buttons để không che
        self.tabWidget.tabBar().setUsesScrollButtons(True)
        self.tabWidget.tabBar().setExpanding(False)
        self.tabWidget.setMovable(True)

        self.conn = get_conn()
        self.current_user = current_user

        # repos
        self.repo_prod = ProductsRepo(self.conn)
        self.repo_sup = SuppliersRepo(self.conn)
        self.repo_rep = RepresentativesRepo(self.conn)
        self.repo_cat = CategoriesRepo(self.conn)
        self.repo_unit = UnitsRepo(self.conn)
        self.repo_sto = StoragesRepo(self.conn)
        self.repo_inv = InventoryRepo(self.conn)
        self.repo_imp = ImportRepo(self.conn)
        self.repo_exp = ExportRepo(self.conn)
        self.repo_trf = TransferRepo(self.conn)
        self.repo_user = UsersRepo(self.conn)
        self.repo_log = LogRepo(self.conn)

        self.bind_events()
        self.refresh_all()

    # -------- Bulletin --------
    def load_bulletin(self):
        if BULLETIN_PATH.exists():
            self.txtBulletin.setPlainText(BULLETIN_PATH.read_text(encoding="utf-8"))
        else:
            self.txtBulletin.setPlainText("")

    def save_bulletin(self):
        BULLETIN_PATH.write_text(self.txtBulletin.toPlainText(), encoding="utf-8")
        self.statusbar.showMessage("Đã lưu bảng tin", 3000)

    # ------------- Bind -------------
    def bind_events(self):
        # Refresh
        self.btnRefresh.clicked.connect(self.refresh_all)
        # Bulletin
        self.btnSaveBulletin.clicked.connect(self.save_bulletin)

        # Products
        self.btnSearchProduct.clicked.connect(self.load_products)
        self.btnAddProduct.clicked.connect(self.add_product)
        self.btnDeleteProduct.clicked.connect(self.del_product)
        # Suppliers
        self.btnSearchSupplier.clicked.connect(self.load_suppliers)
        self.btnAddSupplier.clicked.connect(self.add_supplier)
        self.btnAddRep.clicked.connect(self.add_representative)
        # Categories
        self.btnAddCategory.clicked.connect(self.add_category)
        self.btnDeleteCategory.clicked.connect(self.del_category)
        # Units
        self.btnAddUnit.clicked.connect(self.add_unit)
        self.btnDeleteUnit.clicked.connect(self.del_unit)
        # Storages
        self.btnSearchStorage.clicked.connect(self.load_storages)
        self.btnAddStorage.clicked.connect(self.add_storage)
        # Inventory
        self.btnSearchInventory.clicked.connect(self.load_inventory)
        self.btnAdjustStock.clicked.connect(self.adjust_inventory)
        # Imports
        self.btnAddImport.clicked.connect(self.add_import)
        self.btnAddImportDetail.clicked.connect(self.add_import_detail)
        self.btnApproveImport.clicked.connect(lambda: self.update_import_status("APPROVED"))
        self.btnCompleteImport.clicked.connect(lambda: self.complete_import())
        self.btnCancelImport.clicked.connect(lambda: self.update_import_status("CANCELLED"))
        # Exports
        self.btnAddExport.clicked.connect(self.add_export)
        self.btnAddExportDetail.clicked.connect(self.add_export_detail)
        self.btnApproveExport.clicked.connect(lambda: self.update_export_status("APPROVED"))
        self.btnCompleteExport.clicked.connect(lambda: self.complete_export())
        self.btnCancelExport.clicked.connect(lambda: self.update_export_status("CANCELLED"))
        # Transfers
        self.btnAddTransfer.clicked.connect(self.add_transfer)
        self.btnAddTransferDetail.clicked.connect(self.add_transfer_detail)
        self.btnApproveTransfer.clicked.connect(lambda: self.update_transfer_status("APPROVED"))
        self.btnCompleteTransfer.clicked.connect(lambda: self.complete_transfer())
        self.btnCancelTransfer.clicked.connect(lambda: self.update_transfer_status("CANCELLED"))
        # Users
        self.btnAddUser.clicked.connect(self.add_user)
        self.btnActivateUser.clicked.connect(lambda: self.set_user_active(True))
        self.btnDeactivateUser.clicked.connect(lambda: self.set_user_active(False))

    # ------------- Dashboard -------------
    def update_dashboard(self):
        cur = self.conn.cursor()
        prod = cur.execute("SELECT COUNT(*) FROM products").fetchone()[0]
        inv = cur.execute("SELECT COUNT(*) FROM inventory").fetchone()[0]
        low = cur.execute("SELECT COUNT(*) FROM inventory WHERE minimum_stock IS NOT NULL AND quantity <= minimum_stock").fetchone()[0]
        self.lblProdCount.setText(str(prod))
        self.lblInvCount.setText(str(inv))
        self.lblLowCount.setText(str(low))

    # ------------- Products -------------
    def load_products(self):
        kw = self.txtSearchProduct.text().strip()
        rows = self.repo_prod.list(kw)
        headers = ["ID","Tên","ĐVT","Nhà CC","Danh mục","Quy cách","Ghi chú"]
        self.fill_table(self.tblProducts, headers, rows)

    def add_product(self):
        dlg = ProductDialog(self.conn, parent=self)
        if dlg.exec_()==QtWidgets.QDialog.Accepted:
            try:
                new_id = self.repo_prod.add(dlg.data())
                self.repo_log.add("INFO", self.current_user["username"], "ADD_PRODUCT", new_id)
                self.load_products(); self.update_dashboard(); self.load_logs()
            except Exception as e:
                error(str(e))

    def del_product(self):
        if not require_manager(self.current_user):
            error("Chỉ MANAGER được xóa"); return
        tbl = self.tblProducts; sel = tbl.selectedItems()
        if not sel: return
        pid = tbl.item(sel[0].row(),0).text()
        if QtWidgets.QMessageBox.question(self,"Xóa",f"Xóa sản phẩm {pid}?")==QtWidgets.QMessageBox.Yes:
            try:
                self.repo_prod.delete(pid)
                self.repo_log.add("WARNING", self.current_user["username"], "DELETE_PRODUCT", pid)
                self.load_products(); self.update_dashboard(); self.load_logs()
            except Exception as e:
                error(str(e))

    # ------------- Suppliers & Reps -------------
    def load_suppliers(self):
        kw = self.txtSearchSupplier.text().strip()
        rows = self.repo_sup.list(kw)
        self.fill_table(self.tblSuppliers, ["ID","Công ty","Địa chỉ","Ghi chú"], rows)
        if rows:
            self.load_reps(rows[0]["id"])
        else:
            self.fill_table(self.tblReps, ["ID","Tên","Phone","Email","Primary"], [])

    def load_reps(self, supplier_id):
        reps = self.repo_rep.list_by_supplier(supplier_id)
        self.fill_table(self.tblReps, ["ID","Tên","Phone","Email","Primary"], reps)

    def add_supplier(self):
        dlg = SupplierDialog(self.conn, parent=self)
        if dlg.exec_()==QtWidgets.QDialog.Accepted:
            data = dlg.data()
            try:
                sid = self.repo_sup.add(data)
                self.repo_log.add("INFO", self.current_user["username"], "ADD_SUPPLIER", sid)
                self.load_suppliers(); self.load_logs()
            except Exception as e:
                error(str(e))

    def add_representative(self):
        tbl = self.tblSuppliers; sel = tbl.selectedItems()
        if not sel: return
        sid = tbl.item(sel[0].row(),0).text()
        dlg = RepresentativeDialog(sid, parent=self)
        if dlg.exec_()==QtWidgets.QDialog.Accepted:
            try:
                rid = self.repo_rep.add(dlg.data())
                self.repo_log.add("INFO", self.current_user["username"], "ADD_REP", rid)
                self.load_reps(sid); self.load_logs()
            except Exception as e:
                error(str(e))

    # ------------- Categories -------------
    def load_categories(self):
        rows = self.repo_cat.list()
        self.fill_table(self.tblCategories, ["ID","Tên","Mô tả","Cha"], rows)

    def add_category(self):
        dlg = CategoryDialog(self.conn, parent=self)
        if dlg.exec_()==QtWidgets.QDialog.Accepted:
            try:
                cid = self.repo_cat.add(dlg.data())
                self.repo_log.add("INFO", self.current_user["username"], "ADD_CATEGORY", cid)
                self.load_categories(); self.load_logs()
            except Exception as e:
                error(str(e))

    def del_category(self):
        if not require_manager(self.current_user):
            error("Chỉ MANAGER được xóa"); return
        tbl = self.tblCategories; sel = tbl.selectedItems()
        if not sel: return
        cid = tbl.item(sel[0].row(),0).text()
        try:
            self.repo_cat.delete(cid)
            self.repo_log.add("WARNING", self.current_user["username"], "DELETE_CATEGORY", cid)
            self.load_categories(); self.load_logs()
        except Exception as e:
            error(str(e))

    # ------------- Units -------------
    def load_units(self):
        rows = self.repo_unit.list()
        self.fill_table(self.tblUnits, ["ID","Tên","Mô tả"], rows)

    def add_unit(self):
        dlg = UnitDialog(parent=self)
        if dlg.exec_()==QtWidgets.QDialog.Accepted:
            try:
                uid = self.repo_unit.add(dlg.data())
                self.repo_log.add("INFO", self.current_user["username"], "ADD_UNIT", uid)
                self.load_units(); self.load_logs()
            except Exception as e:
                error(str(e))

    def del_unit(self):
        if not require_manager(self.current_user):
            error("Chỉ MANAGER được xóa"); return
        tbl = self.tblUnits; sel = tbl.selectedItems()
        if not sel: return
        uid = tbl.item(sel[0].row(),0).text()
        try:
            self.repo_unit.delete(uid)
            self.repo_log.add("WARNING", self.current_user["username"], "DELETE_UNIT", uid)
            self.load_units(); self.load_logs()
        except Exception as e:
            error(str(e))

    # ------------- Storages -------------
    def load_storages(self):
        kw = self.txtSearchStorage.text().strip()
        rows = self.repo_sto.list(kw)
        self.fill_table(self.tblStorages, ["ID","Tên","Vị trí","Quản lý","Ghi chú"], rows)

    def add_storage(self):
        dlg = StorageDialog(self.conn, parent=self)
        if dlg.exec_()==QtWidgets.QDialog.Accepted:
            try:
                sid = self.repo_sto.add(dlg.data())
                self.repo_log.add("INFO", self.current_user["username"], "ADD_STORAGE", sid)
                self.load_storages(); self.load_logs()
            except Exception as e:
                error(str(e))

    # ------------- Inventory -------------
    def load_inventory(self):
        kw = self.txtSearchInventory.text().strip()
        rows = self.repo_inv.list(kw)
        self.fill_table(self.tblInventory, ["ID","Sản phẩm","Kho","SL","Tối thiểu","Ghi chú"], rows)

    def adjust_inventory(self):
        if not require_manager(self.current_user):
            error("Chỉ MANAGER điều chỉnh tồn"); return
        dlg = InventoryDialog(self.conn, parent=self)
        if dlg.exec_()==QtWidgets.QDialog.Accepted:
            try:
                inv_id = self.repo_inv.upsert(dlg.data())
                self.repo_log.add("INFO", self.current_user["username"], "ADJUST_INVENTORY", inv_id)
                self.load_inventory(); self.update_dashboard(); self.load_logs()
            except Exception as e:
                error(str(e))

    # ------------- Imports -------------
    def load_imports(self):
        rows = self.repo_imp.list()
        self.fill_table(self.tblImports, ["ID","supplier_id","storage_id","created_by_id","import_date","status","note"], rows)

    def load_import_details(self, iid):
        rows = self.repo_imp.details(iid)
        self.fill_table(self.tblImportDetails, ["ID","Product","Tên","SL","Đơn giá","Ghi chú"], rows)

    def add_import(self):
        dlg = ImportDialog(self.conn, parent=self)
        if dlg.exec_()==QtWidgets.QDialog.Accepted:
            data = dlg.data(self.current_user["id"])
            iid = self.repo_imp.add(data)
            self.repo_log.add("INFO", self.current_user["username"], "ADD_IMPORT", iid)
            self.load_imports(); self.load_logs()

    def add_import_detail(self):
        sel = self.tblImports.selectedItems()
        if not sel: return
        iid = self.tblImports.item(sel[0].row(),0).text()
        dlg = ImportDetailDialog(self.conn, parent=self)
        if dlg.exec_()==QtWidgets.QDialog.Accepted:
            self.repo_imp.add_detail(dlg.data(iid))
            self.repo_log.add("INFO", self.current_user["username"], "ADD_IMPORT_DETAIL", iid)
            self.load_import_details(iid); self.load_logs()

    def update_import_status(self, status):
        if status in ("APPROVED","CANCELLED") and not require_manager(self.current_user):
            error("Chỉ MANAGER được duyệt/hủy"); return
        sel = self.tblImports.selectedItems()
        if not sel: return
        iid = self.tblImports.item(sel[0].row(),0).text()
        row_status = self.tblImports.item(sel[0].row(),5).text()
        if status=="APPROVED" and row_status!="PENDING":
            error("Chỉ duyệt khi PENDING"); return
        if status=="CANCELLED" and row_status=="COMPLETED":
            error("Không hủy khi COMPLETED"); return
        self.repo_imp.update_status(iid, status, self.current_user["id"] if status=="APPROVED" else None)
        self.repo_log.add("WARNING", self.current_user["username"], f"{status}_IMPORT", iid)
        self.load_imports(); self.load_logs()

    def complete_import(self):
        if not require_manager(self.current_user):
            error("Chỉ MANAGER hoàn thành"); return
        sel = self.tblImports.selectedItems()
        if not sel: return
        iid = self.tblImports.item(sel[0].row(),0).text()
        row_status = self.tblImports.item(sel[0].row(),5).text()
        if row_status!="APPROVED":
            error("Chỉ hoàn thành khi APPROVED"); return
        storage_id = self.tblImports.item(sel[0].row(),2).text()
        details = self.repo_imp.details(iid)
        for d in details:
            self.repo_inv.add_stock(d["product_id"], storage_id, d["quantity"], f"Nhập {iid}")
        self.repo_imp.update_status(iid, "COMPLETED")
        self.repo_log.add("INFO", self.current_user["username"], "COMPLETE_IMPORT", iid)
        self.load_imports(); self.load_inventory(); self.update_dashboard(); self.load_logs()

    # ------------- Exports -------------
    def load_exports(self):
        rows = self.repo_exp.list()
        self.fill_table(self.tblExports, ["ID","supplier_id","representative_id","storage_id","delivery_address","created_by_id","export_date","status","note"], rows)

    def load_export_details(self, eid):
        rows = self.repo_exp.details(eid)
        self.fill_table(self.tblExportDetails, ["ID","Product","Tên","SL","Đơn giá","Giảm %","Ghi chú"], rows)

    def add_export(self):
        dlg = ExportDialog(self.conn, parent=self)
        if dlg.exec_()==QtWidgets.QDialog.Accepted:
            data = dlg.data(self.current_user["id"])
            if not data["representative_id"]:
                error("Phải chọn đại diện thuộc supplier"); return
            eid = self.repo_exp.add(data)
            self.repo_log.add("INFO", self.current_user["username"], "ADD_EXPORT", eid)
            self.load_exports(); self.load_logs()

    def add_export_detail(self):
        sel = self.tblExports.selectedItems()
        if not sel: return
        eid = self.tblExports.item(sel[0].row(),0).text()
        dlg = ExportDetailDialog(self.conn, parent=self)
        if dlg.exec_()==QtWidgets.QDialog.Accepted:
            d = dlg.data(eid)
            if not (0 <= d["discount"] <= 100):
                error("Discount 0-100"); return
            self.repo_exp.add_detail(d)
            self.repo_log.add("INFO", self.current_user["username"], "ADD_EXPORT_DETAIL", eid)
            self.load_export_details(eid); self.load_logs()

    def update_export_status(self, status):
        if status in ("APPROVED","CANCELLED") and not require_manager(self.current_user):
            error("Chỉ MANAGER được duyệt/hủy"); return
        sel = self.tblExports.selectedItems()
        if not sel: return
        eid = self.tblExports.item(sel[0].row(),0).text()
        row_status = self.tblExports.item(sel[0].row(),7).text()
        if status=="APPROVED" and row_status!="PENDING":
            error("Chỉ duyệt khi PENDING"); return
        if status=="CANCELLED" and row_status=="COMPLETED":
            error("Không hủy khi COMPLETED"); return
        if status=="APPROVED":
            storage_id = self.tblExports.item(sel[0].row(),3).text()
            for d in self.repo_exp.details(eid):
                inv = self.repo_inv.get(d["product_id"], storage_id)
                if not inv or inv["quantity"] < d["quantity"]:
                    error(f"Không đủ hàng {d['product_id']}, cần {d['quantity']}, có {inv['quantity'] if inv else 0}")
                    return
        self.repo_exp.update_status(eid, status, self.current_user["id"] if status=="APPROVED" else None)
        self.repo_log.add("WARNING", self.current_user["username"], f"{status}_EXPORT", eid)
        self.load_exports(); self.load_logs()

    def complete_export(self):
        if not require_manager(self.current_user):
            error("Chỉ MANAGER hoàn thành"); return
        sel = self.tblExports.selectedItems()
        if not sel: return
        eid = self.tblExports.item(sel[0].row(),0).text()
        row_status = self.tblExports.item(sel[0].row(),7).text()
        if row_status!="APPROVED":
            error("Chỉ hoàn thành khi APPROVED"); return
        storage_id = self.tblExports.item(sel[0].row(),3).text()
        for d in self.repo_exp.details(eid):
            self.repo_inv.reduce_stock(d["product_id"], storage_id, d["quantity"], f"Xuất {eid}")
        self.repo_exp.update_status(eid, "COMPLETED")
        self.repo_log.add("INFO", self.current_user["username"], "COMPLETE_EXPORT", eid)
        self.load_exports(); self.load_inventory(); self.update_dashboard(); self.load_logs()

    # ------------- Transfers -------------
    def load_transfers(self):
        rows = self.repo_trf.list()
        self.fill_table(self.tblTransfers, ["ID","from_storage_id","to_storage_id","created_by_id","transfer_date","status","note"], rows)

    def load_transfer_details(self, tid):
        rows = self.repo_trf.details(tid)
        self.fill_table(self.tblTransferDetails, ["ID","Product","Tên","SL","Ghi chú"], rows)

    def add_transfer(self):
        dlg = TransferDialog(self.conn, parent=self)
        if dlg.exec_()==QtWidgets.QDialog.Accepted:
            try:
                tid = self.repo_trf.add(dlg.data(self.current_user["id"]))
                self.repo_log.add("INFO", self.current_user["username"], "ADD_TRANSFER", tid)
                self.load_transfers(); self.load_logs()
            except Exception as e:
                error(str(e))

    def add_transfer_detail(self):
        sel = self.tblTransfers.selectedItems()
        if not sel: return
        tid = self.tblTransfers.item(sel[0].row(),0).text()
        dlg = TransferDetailDialog(self.conn, parent=self)
        if dlg.exec_()==QtWidgets.QDialog.Accepted:
            self.repo_trf.add_detail(dlg.data(tid))
            self.repo_log.add("INFO", self.current_user["username"], "ADD_TRANSFER_DETAIL", tid)
            self.load_transfer_details(tid); self.load_logs()

    def update_transfer_status(self, status):
        if status in ("APPROVED","CANCELLED") and not require_manager(self.current_user):
            error("Chỉ MANAGER được duyệt/hủy"); return
        sel = self.tblTransfers.selectedItems()
        if not sel: return
        tid = self.tblTransfers.item(sel[0].row(),0).text()
        row_status = self.tblTransfers.item(sel[0].row(),5).text()
        if status=="APPROVED" and row_status!="PENDING":
            error("Chỉ duyệt khi PENDING"); return
        if status=="CANCELLED" and row_status=="COMPLETED":
            error("Không hủy khi COMPLETED"); return
        if status=="APPROVED":
            from_storage = self.tblTransfers.item(sel[0].row(),1).text()
            for d in self.repo_trf.details(tid):
                inv = self.repo_inv.get(d["product_id"], from_storage)
                if not inv or inv["quantity"] < d["quantity"]:
                    error(f"Không đủ hàng {d['product_id']} tại kho {from_storage}")
                    return
        self.repo_trf.update_status(tid, status, self.current_user["id"] if status=="APPROVED" else None)
        self.repo_log.add("WARNING", self.current_user["username"], f"{status}_TRANSFER", tid)
        self.load_transfers(); self.load_logs()

    def complete_transfer(self):
        if not require_manager(self.current_user):
            error("Chỉ MANAGER hoàn thành"); return
        sel = self.tblTransfers.selectedItems()
        if not sel: return
        tid = self.tblTransfers.item(sel[0].row(),0).text()
        row_status = self.tblTransfers.item(sel[0].row(),5).text()
        if row_status!="APPROVED":
            error("Chỉ hoàn thành khi APPROVED"); return
        from_storage = self.tblTransfers.item(sel[0].row(),1).text()
        to_storage = self.tblTransfers.item(sel[0].row(),2).text()
        for d in self.repo_trf.details(tid):
            self.repo_inv.reduce_stock(d["product_id"], from_storage, d["quantity"], f"Chuyển {tid}")
            self.repo_inv.add_stock(d["product_id"], to_storage, d["quantity"], f"Nhận {tid}")
        self.repo_trf.update_status(tid, "COMPLETED")
        self.repo_log.add("INFO", self.current_user["username"], "COMPLETE_TRANSFER", tid)
        self.load_transfers(); self.load_inventory(); self.update_dashboard(); self.load_logs()

    # ------------- Users -------------
    def load_users(self):
        rows = self.repo_user.list()
        self.fill_table(self.tblUsers, ["ID","Username","Hiển thị","Phone","Email","Position","Active"], rows)

    def add_user(self):
        if not require_manager(self.current_user):
            error("Chỉ MANAGER thêm user"); return
        dlg = UserDialog(parent=self)
        if dlg.exec_()==QtWidgets.QDialog.Accepted:
            uid = self.repo_user.add(dlg.data())
            self.repo_log.add("INFO", self.current_user["username"], "ADD_USER", uid)
            self.load_users(); self.load_logs()

    def set_user_active(self, active=True):
        if not require_manager(self.current_user):
            error("Chỉ MANAGER"); return
        sel = self.tblUsers.selectedItems()
        if not sel: return
        uid = self.tblUsers.item(sel[0].row(),0).text()
        self.repo_user.set_active(uid, active)
        self.repo_log.add("WARNING", self.current_user["username"], ("ACTIVATE" if active else "DEACTIVATE")+"_USER", uid)
        self.load_users(); self.load_logs()

    # ------------- Logs -------------
    def load_logs(self):
        rows = self.repo_log.list(200)
        self.fill_table(self.tblLogs, ["Level","User","Action","Details","Time"], rows)

    # ------------- Helpers -------------
    def fill_table(self, tbl, headers, rows):
        tbl.setAlternatingRowColors(True)
        tbl.setColumnCount(len(headers))
        tbl.setHorizontalHeaderLabels(headers)
        tbl.setRowCount(len(rows))
        for r, row in enumerate(rows):
            for c, val in enumerate(row):
                item = QtWidgets.QTableWidgetItem(str(val))
                tbl.setItem(r, c, item)

        header = tbl.horizontalHeader()
        header.setDefaultSectionSize(140)
        header.setSectionResizeMode(QtWidgets.QHeaderView.Fixed)
        if len(headers) > 0:
            header.setSectionResizeMode(0, QtWidgets.QHeaderView.ResizeToContents)
        header.setStretchLastSection(True)

        # Ẩn cột vertical header (cột trắng bên trái)
        tbl.verticalHeader().setVisible(False)

        tbl.resizeRowsToContents()

    def refresh_all(self):
        self.load_bulletin()
        self.update_dashboard()
        self.load_products()
        self.load_suppliers()
        self.load_categories()
        self.load_units()
        self.load_storages()
        self.load_inventory()
        self.load_imports()
        self.load_exports()
        self.load_transfers()
        self.load_users()
        self.load_logs()

    def closeEvent(self, ev):
        self.conn.close()
        super().closeEvent(ev)

def main():
    if not DB_PATH.exists():
        import create_db
        create_db.init_db()

    app = QtWidgets.QApplication(sys.argv)

    conn = get_conn()
    try:
        login = LoginDialog(conn)
        if login.exec_() != QtWidgets.QDialog.Accepted:
            conn.close()
            sys.exit(0)
        user = login.get_user()
        if not user:
            QtWidgets.QMessageBox.critical(None, "Error", "Đăng nhập thất bại")
            conn.close()
            sys.exit(0)
    finally:
        conn.close()

    win = MainWindow(user)
    win.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()