from .base_repo import BaseRepo
def gen_id(count): return f"ST{count:05d}"

class StoragesRepo(BaseRepo):
    def managers(self):
        return self.fetchall("SELECT id, display_name FROM users WHERE position='MANAGER' AND is_active=1")

    def list(self, kw=""):
        if kw:
            return self.fetchall("""
                SELECT st.id, st.display_name, st.location, u.display_name manager, IFNULL(st.note,'') note
                FROM storages st JOIN users u ON u.id=st.manager_id
                WHERE st.display_name LIKE ? OR st.location LIKE ?
                ORDER BY st.created_at DESC
            """, (f"%{kw}%", f"%{kw}%"))
        return self.fetchall("""
            SELECT st.id, st.display_name, st.location, u.display_name manager, IFNULL(st.note,'') note
            FROM storages st JOIN users u ON u.id=st.manager_id
            ORDER BY st.created_at DESC
        """)

    def add(self, data):
        cnt = self.fetchone("SELECT COUNT(*) FROM storages")[0] + 1
        new_id = gen_id(cnt)
        self.execute("""
            INSERT INTO storages (id, display_name, location, manager_id, note)
            VALUES (?,?,?,?,?)
        """, (new_id, data["display_name"], data["location"], data["manager_id"], data["note"]))
        return new_id