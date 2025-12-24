from PyQt5 import QtWidgets
class CategoryDialog(QtWidgets.QDialog):
    def __init__(self, conn, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Danh mục")
        self.conn = conn
        layout = QtWidgets.QFormLayout(self)
        self.txtName = QtWidgets.QLineEdit()
        self.txtDesc = QtWidgets.QLineEdit()
        self.cboParent = QtWidgets.QComboBox()
        self.cboParent.addItem("Không", None)
        cur = self.conn.cursor()
        for row in cur.execute("SELECT id, display_name FROM categories"):
            self.cboParent.addItem(f"{row['id']} - {row['display_name']}", row['id'])
        layout.addRow("Tên", self.txtName)
        layout.addRow("Mô tả", self.txtDesc)
        layout.addRow("Cha", self.cboParent)
        btns = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
        layout.addRow(btns); btns.accepted.connect(self.accept); btns.rejected.connect(self.reject)
    def data(self):
        return {
            "display_name": self.txtName.text().strip(),
            "description": self.txtDesc.text().strip(),
            "parent_id": self.cboParent.currentData()
        }