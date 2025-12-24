from PyQt5 import QtWidgets

class ImportDialog(QtWidgets.QDialog):
    def __init__(self, conn, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Phiếu nhập")
        self.conn = conn
        layout = QtWidgets.QFormLayout(self)
        self.cboSupplier = QtWidgets.QComboBox()
        self.cboStorage = QtWidgets.QComboBox()
        self.txtNote = QtWidgets.QLineEdit()
        layout.addRow("Nhà cung cấp", self.cboSupplier)
        layout.addRow("Kho", self.cboStorage)
        layout.addRow("Ghi chú", self.txtNote)
        btns = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
        layout.addRow(btns); btns.accepted.connect(self.accept); btns.rejected.connect(self.reject)
        self.load_refs()
    def load_refs(self):
        cur = self.conn.cursor()
        for row in cur.execute("SELECT id, company_name FROM suppliers ORDER BY id"):
            self.cboSupplier.addItem(f"{row['id']} - {row['company_name']}", row['id'])
        for row in cur.execute("SELECT id, display_name FROM storages ORDER BY id"):
            self.cboStorage.addItem(f"{row['id']} - {row['display_name']}", row['id'])
    def data(self, user_id):
        return {
            "supplier_id": self.cboSupplier.currentData(),
            "storage_id": self.cboStorage.currentData(),
            "created_by_id": user_id,
            "note": self.txtNote.text().strip()
        }

class ImportDetailDialog(QtWidgets.QDialog):
    def __init__(self, conn, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Chi tiết nhập")
        self.conn = conn
        layout = QtWidgets.QFormLayout(self)
        self.cboProduct = QtWidgets.QComboBox()
        self.spinQty = QtWidgets.QSpinBox(); self.spinQty.setRange(1, 10_000_000)
        self.spinPrice = QtWidgets.QDoubleSpinBox(); self.spinPrice.setRange(0, 1_000_000_000); self.spinPrice.setDecimals(0)
        self.txtNote = QtWidgets.QLineEdit()
        layout.addRow("Sản phẩm", self.cboProduct)
        layout.addRow("Số lượng", self.spinQty)
        layout.addRow("Đơn giá", self.spinPrice)
        layout.addRow("Ghi chú", self.txtNote)
        btns = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
        layout.addRow(btns); btns.accepted.connect(self.accept); btns.rejected.connect(self.reject)
        self.load_refs()
    def load_refs(self):
        cur = self.conn.cursor()
        for row in cur.execute("SELECT id, display_name FROM products ORDER BY id"):
            self.cboProduct.addItem(f"{row['id']} - {row['display_name']}", row['id'])
    def data(self, import_id):
        return {
            "import_id": import_id,
            "product_id": self.cboProduct.currentData(),
            "quantity": self.spinQty.value(),
            "unit_price": self.spinPrice.value(),
            "note": self.txtNote.text().strip()
        }