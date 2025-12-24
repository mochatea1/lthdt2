from .base_repo import BaseRepo
def gen_id(c): return f"EXP{c:05d}"
def gen_detail_id(c): return f"EXPD{c:06d}"

class ExportRepo(BaseRepo):
    def list(self, status=None):
        if status:
            return self.fetchall("SELECT * FROM exports WHERE status=? ORDER BY created_at DESC", (status,))
        return self.fetchall("SELECT * FROM exports ORDER BY created_at DESC")

    def add(self, data):
        cnt = self.fetchone("SELECT COUNT(*) FROM exports")[0] + 1
        new_id = gen_id(cnt)
        self.execute("""
            INSERT INTO exports (id, supplier_id, representative_id, storage_id, delivery_address,
                                 created_by_id, export_date, status, note)
            VALUES (?,?,?,?,?, ?, datetime('now'), ?, ?)
        """, (new_id, data["supplier_id"], data["representative_id"], data["storage_id"],
              data["delivery_address"], data["created_by_id"], "PENDING", data["note"]))
        return new_id

    def add_detail(self, data):
        cnt = self.fetchone("SELECT COUNT(*) FROM export_details")[0] + 1
        new_id = gen_detail_id(cnt)
        self.execute("""
            INSERT INTO export_details (id, export_id, product_id, quantity, unit_price, discount, note)
            VALUES (?,?,?,?,?,?,?)
        """, (new_id, data["export_id"], data["product_id"], data["quantity"],
              data["unit_price"], data["discount"], data["note"]))
        return new_id

    def details(self, eid):
        return self.fetchall("""
            SELECT d.id, d.product_id, p.display_name, d.quantity, d.unit_price, d.discount, IFNULL(d.note,'')
            FROM export_details d JOIN products p ON p.id=d.product_id
            WHERE d.export_id=?
        """, (eid,))

    def update_status(self, eid, status, approved_by=None):
        if status == "APPROVED":
            self.execute("UPDATE exports SET status=?, approved_by_id=?, approved_at=datetime('now') WHERE id=?",
                         (status, approved_by, eid))
        else:
            self.execute("UPDATE exports SET status=? WHERE id=?", (status, eid))