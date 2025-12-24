from .base_repo import BaseRepo
def gen_id(c): return f"IMP{c:05d}"
def gen_detail_id(c): return f"IMPD{c:06d}"

class ImportRepo(BaseRepo):
    def list(self, status=None):
        if status:
            return self.fetchall("SELECT * FROM imports WHERE status=? ORDER BY created_at DESC", (status,))
        return self.fetchall("SELECT * FROM imports ORDER BY created_at DESC")

    def add(self, data):
        cnt = self.fetchone("SELECT COUNT(*) FROM imports")[0] + 1
        new_id = gen_id(cnt)
        self.execute("""
            INSERT INTO imports (id, supplier_id, storage_id, created_by_id, import_date, status, note)
            VALUES (?,?,?,?,datetime('now'),?,?)
        """, (new_id, data["supplier_id"], data["storage_id"], data["created_by_id"], "PENDING", data["note"]))
        return new_id

    def add_detail(self, data):
        cnt = self.fetchone("SELECT COUNT(*) FROM import_details")[0] + 1
        new_id = gen_detail_id(cnt)
        self.execute("""
            INSERT INTO import_details (id, import_id, product_id, quantity, unit_price, note)
            VALUES (?,?,?,?,?,?)
        """, (new_id, data["import_id"], data["product_id"], data["quantity"], data["unit_price"], data["note"]))
        return new_id

    def details(self, iid):
        return self.fetchall("""
            SELECT d.id, d.product_id, p.display_name, d.quantity, d.unit_price, IFNULL(d.note,'')
            FROM import_details d JOIN products p ON p.id=d.product_id
            WHERE d.import_id=?
        """, (iid,))

    def update_status(self, iid, status, approved_by=None):
        if status == "APPROVED":
            self.execute("UPDATE imports SET status=?, approved_by_id=?, approved_at=datetime('now') WHERE id=?",
                         (status, approved_by, iid))
        else:
            self.execute("UPDATE imports SET status=? WHERE id=?", (status, iid))