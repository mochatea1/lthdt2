from PyQt5 import QtWidgets

class ExportDialog(QtWidgets.QDialog):
    def __init__(self, conn, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Phiếu xuất")
        self.conn = conn
        layout = QtWidgets.QFormLayout(self)
        self.cboSupplier = QtWidgets.QComboBox()
        self.cboRep = QtWidgets.QComboBox()
        self.cboStorage = QtWidgets.QComboBox()
        self.txtAddr = QtWidgets.QLineEdit()
        self.txtNote = QtWidgets.QLineEdit()
        layout.addRow("Nhà cung cấp", self.cboSupplier)
        layout.addRow("Đại diện", self.cboRep)
        layout.addRow("Kho", self.cboStorage)
        layout.addRow("Địa chỉ giao", self.txtAddr)
        layout.addRow("Ghi chú", self.txtNote)
        btns = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
        layout.addRow(btns); btns.accepted.connect(self.accept); btns.rejected.connect(self.reject)
        self.cboSupplier.currentIndexChanged.connect(self.load_reps)
        self.load_suppliers(); self.load_storages(); self.load_reps()

    def load_suppliers(self):
        cur = self.conn.cursor()
        self.cboSupplier.clear()
        for row in cur.execute("SELECT id, company_name FROM suppliers ORDER BY id"):
            self.cboSupplier.addItem(f"{row['id']} - {row['company_name']}", row['id'])

    def load_storages(self):
        cur = self.conn.cursor()
        self.cboStorage.clear()
        for row in cur.execute("SELECT id, display_name FROM storages ORDER BY id"):
            self.cboStorage.addItem(f"{row['id']} - {row['display_name']}", row['id'])

    def load_reps(self):
        sid = self.cboSupplier.currentData()
        cur = self.conn.cursor()
        self.cboRep.clear()
        if sid:
            for row in cur.execute("SELECT id, name FROM representatives WHERE supplier_id=? ORDER BY is_primary DESC", (sid,)):
                self.cboRep.addItem(f"{row['id']} - {row['name']}", row['id'])

    def data(self, user_id):
        return {
            "supplier_id": self.cboSupplier.currentData(),
            "representative_id": self.cboRep.currentData(),
            "storage_id": self.cboStorage.currentData(),
            "delivery_address": self.txtAddr.text().strip(),
            "created_by_id": user_id,
            "note": self.txtNote.text().strip()
        }

class ExportDetailDialog(QtWidgets.QDialog):
    def __init__(self, conn, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Chi tiết xuất")
        self.conn = conn
        layout = QtWidgets.QFormLayout(self)
        self.cboProduct = QtWidgets.QComboBox()
        self.spinQty = QtWidgets.QSpinBox(); self.spinQty.setRange(1, 10_000_000)
        self.spinPrice = QtWidgets.QDoubleSpinBox(); self.spinPrice.setRange(0, 1_000_000_000); self.spinPrice.setDecimals(0)
        self.spinDiscount = QtWidgets.QSpinBox(); self.spinDiscount.setRange(0, 100)
        self.txtNote = QtWidgets.QLineEdit()
        layout.addRow("Sản phẩm", self.cboProduct)
        layout.addRow("Số lượng", self.spinQty)
        layout.addRow("Đơn giá", self.spinPrice)
        layout.addRow("Giảm (%)", self.spinDiscount)
        layout.addRow("Ghi chú", self.txtNote)
        btns = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
        layout.addRow(btns); btns.accepted.connect(self.accept); btns.rejected.connect(self.reject)
        self.load_refs()
    def load_refs(self):
        cur = self.conn.cursor()
        for row in cur.execute("SELECT id, display_name FROM products ORDER BY id"):
            self.cboProduct.addItem(f"{row['id']} - {row['display_name']}", row['id'])
    def data(self, export_id):
        return {
            "export_id": export_id,
            "product_id": self.cboProduct.currentData(),
            "quantity": self.spinQty.value(),
            "unit_price": self.spinPrice.value(),
            "discount": self.spinDiscount.value(),
            "note": self.txtNote.text().strip()
        }