from .base_repo import BaseRepo
def gen_id(count): return f"P{count:05d}"

class ProductsRepo(BaseRepo):
    def list(self, kw=""):
        if kw:
            return self.fetchall("""
                SELECT p.id, p.display_name, cu.display_name unit_name,
                       s.company_name supplier_name, c.display_name category_name,
                       p.specification, IFNULL(p.note,'') note
                FROM products p
                JOIN calculation_units cu ON cu.id=p.calculation_unit_id
                JOIN suppliers s ON s.id=p.supplier_id
                JOIN categories c ON c.id=p.category_id
                WHERE p.display_name LIKE ? OR p.specification LIKE ?
                ORDER BY p.created_at DESC
            """, (f"%{kw}%", f"%{kw}%"))
        return self.fetchall("""
            SELECT p.id, p.display_name, cu.display_name unit_name,
                   s.company_name supplier_name, c.display_name category_name,
                   p.specification, IFNULL(p.note,'') note
            FROM products p
            JOIN calculation_units cu ON cu.id=p.calculation_unit_id
            JOIN suppliers s ON s.id=p.supplier_id
            JOIN categories c ON c.id=p.category_id
            ORDER BY p.created_at DESC
        """)

    def add(self, data):
        cnt = self.fetchone("SELECT COUNT(*) FROM products")[0] + 1
        new_id = gen_id(cnt)
        self.execute("""
            INSERT INTO products (id, display_name, calculation_unit_id, supplier_id, specification, category_id, note)
            VALUES (?,?,?,?,?,?,?)
        """, (new_id, data["display_name"], data["calculation_unit_id"], data["supplier_id"],
              data["specification"], data["category_id"], data["note"]))
        return new_id

    def delete(self, pid):
        inv = self.fetchone("SELECT COUNT(*) FROM inventory WHERE product_id=?", (pid,))[0]
        if inv > 0:
            raise ValueError("Sản phẩm đang có tồn kho, không thể xóa")
        self.execute("DELETE FROM products WHERE id=?", (pid,))