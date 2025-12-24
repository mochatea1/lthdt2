from .base_repo import BaseRepo
def gen_id(count): return f"INV{count:06d}"

class InventoryRepo(BaseRepo):
    def list(self, kw=""):
        if kw:
            return self.fetchall("""
                SELECT inv.id, p.display_name product, s.display_name storage, inv.quantity,
                       IFNULL(inv.minimum_stock,''), IFNULL(inv.note,'')
                FROM inventory inv
                JOIN products p ON p.id=inv.product_id
                JOIN storages s ON s.id=inv.storage_id
                WHERE p.display_name LIKE ? OR s.display_name LIKE ?
                ORDER BY inv.last_updated DESC
            """, (f"%{kw}%", f"%{kw}%"))
        return self.fetchall("""
            SELECT inv.id, p.display_name product, s.display_name storage, inv.quantity,
                   IFNULL(inv.minimum_stock,''), IFNULL(inv.note,'')
            FROM inventory inv
            JOIN products p ON p.id=inv.product_id
            JOIN storages s ON s.id=inv.storage_id
            ORDER BY inv.last_updated DESC
        """)

    def get(self, pid, sid):
        return self.fetchone("SELECT id, quantity FROM inventory WHERE product_id=? AND storage_id=?", (pid, sid))

    def upsert(self, data):
        inv = self.get(data["product_id"], data["storage_id"])
        if inv:
            self.execute("""
                UPDATE inventory SET quantity=?, minimum_stock=?, note=?, last_updated=CURRENT_TIMESTAMP
                WHERE id=?
            """, (data["quantity"], data["minimum_stock"], data["note"], inv["id"]))
            return inv["id"]
        cnt = self.fetchone("SELECT COUNT(*) FROM inventory")[0] + 1
        new_id = gen_id(cnt)
        self.execute("""
            INSERT INTO inventory (id, product_id, storage_id, quantity, minimum_stock, note)
            VALUES (?,?,?,?,?,?)
        """, (new_id, data["product_id"], data["storage_id"], data["quantity"], data["minimum_stock"], data["note"]))
        return new_id

    def add_stock(self, pid, sid, qty, note=""):
        self.execute("""
            UPDATE inventory SET quantity=quantity+?, note=?, last_updated=CURRENT_TIMESTAMP
            WHERE product_id=? AND storage_id=?
        """, (qty, note, pid, sid))

    def reduce_stock(self, pid, sid, qty, note=""):
        inv = self.get(pid, sid)
        if not inv or inv["quantity"] < qty:
            raise ValueError("Không đủ hàng để xuất/chuyển")
        self.execute("""
            UPDATE inventory SET quantity=quantity-?, note=?, last_updated=CURRENT_TIMESTAMP
            WHERE product_id=? AND storage_id=?
        """, (qty, note, pid, sid))