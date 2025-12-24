from .base_repo import BaseRepo
def gen_id(c): return f"TRF{c:05d}"
def gen_detail_id(c): return f"TRFD{c:06d}"

class TransferRepo(BaseRepo):
    def list(self, status=None):
        if status:
            return self.fetchall("SELECT * FROM transfers WHERE status=? ORDER BY created_at DESC", (status,))
        return self.fetchall("SELECT * FROM transfers ORDER BY created_at DESC")

    def add(self, data):
        if data["from_storage_id"] == data["to_storage_id"]:
            raise ValueError("Không thể chuyển cùng 1 kho")
        cnt = self.fetchone("SELECT COUNT(*) FROM transfers")[0] + 1
        new_id = gen_id(cnt)
        self.execute("""
            INSERT INTO transfers (id, from_storage_id, to_storage_id, created_by_id, transfer_date, status, note)
            VALUES (?,?,?,?, datetime('now'), ?, ?)
        """, (new_id, data["from_storage_id"], data["to_storage_id"], data["created_by_id"], "PENDING", data["note"]))
        return new_id

    def add_detail(self, data):
        cnt = self.fetchone("SELECT COUNT(*) FROM transfer_details")[0] + 1
        new_id = gen_detail_id(cnt)
        self.execute("""
            INSERT INTO transfer_details (id, transfer_id, product_id, quantity, note)
            VALUES (?,?,?,?,?)
        """, (new_id, data["transfer_id"], data["product_id"], data["quantity"], data["note"]))
        return new_id

    def details(self, tid):
        return self.fetchall("""
            SELECT d.id, d.product_id, p.display_name, d.quantity, IFNULL(d.note,'')
            FROM transfer_details d JOIN products p ON p.id=d.product_id
            WHERE d.transfer_id=?
        """, (tid,))

    def update_status(self, tid, status, approved_by=None):
        if status == "APPROVED":
            self.execute("UPDATE transfers SET status=?, approved_by_id=?, approved_at=datetime('now') WHERE id=?",
                         (status, approved_by, tid))
        else:
            self.execute("UPDATE transfers SET status=? WHERE id=?", (status, tid))