from .base_repo import BaseRepo
def gen_id(count): return f"R{count:06d}"

class RepresentativesRepo(BaseRepo):
    def list_by_supplier(self, sid):
        return self.fetchall("""
            SELECT id, name, phone, email, is_primary
            FROM representatives WHERE supplier_id=? ORDER BY is_primary DESC, id
        """, (sid,))

    def add(self, data):
        cnt = self.fetchone("SELECT COUNT(*) FROM representatives")[0] + 1
        new_id = gen_id(cnt)
        if data["is_primary"]:
            self.execute("UPDATE representatives SET is_primary=0 WHERE supplier_id=?", (data["supplier_id"],))
        self.execute("""
            INSERT INTO representatives (id, supplier_id, name, phone, email, is_primary)
            VALUES (?,?,?,?,?,?)
        """, (new_id, data["supplier_id"], data["name"], data["phone"], data["email"], 1 if data["is_primary"] else 0))
        return new_id