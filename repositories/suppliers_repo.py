from .base_repo import BaseRepo
def gen_id(count): return f"S{count:05d}"

class SuppliersRepo(BaseRepo):
    def list(self, kw=""):
        if kw:
            return self.fetchall("""
                SELECT id, company_name, address, IFNULL(note,'') note
                FROM suppliers
                WHERE company_name LIKE ? OR address LIKE ?
                ORDER BY created_at DESC
            """, (f"%{kw}%", f"%{kw}%"))
        return self.fetchall("SELECT id, company_name, address, IFNULL(note,'') note FROM suppliers ORDER BY created_at DESC")

    def add(self, data):
        cnt = self.fetchone("SELECT COUNT(*) FROM suppliers")[0] + 1
        new_id = gen_id(cnt)
        self.execute("INSERT INTO suppliers (id, company_name, address, note) VALUES (?,?,?,?)",
                     (new_id, data["company_name"], data["address"], data["note"]))
        return new_id