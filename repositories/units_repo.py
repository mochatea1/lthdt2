from .base_repo import BaseRepo
def gen_id(count): return f"C{count:06d}"

class UnitsRepo(BaseRepo):
    def list(self):
        return self.fetchall("SELECT id, display_name, description FROM calculation_units ORDER BY id")

    def add(self, data):
        cnt = self.fetchone("SELECT COUNT(*) FROM calculation_units")[0] + 1
        new_id = gen_id(cnt)
        self.execute("INSERT INTO calculation_units (id, display_name, description) VALUES (?,?,?)",
                     (new_id, data["display_name"], data["description"]))
        return new_id

    def delete(self, uid):
        used = self.fetchone("SELECT COUNT(*) FROM products WHERE calculation_unit_id=?", (uid,))[0]
        if used > 0:
            raise ValueError("Đơn vị tính đang được sử dụng")
        self.execute("DELETE FROM calculation_units WHERE id=?", (uid,))