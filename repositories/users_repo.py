from .base_repo import BaseRepo

def gen_id(count): return f"U{count:06d}"

class UsersRepo(BaseRepo):
    def list(self, kw=""):
        if kw:
            return self.fetchall("""
                SELECT id, username, display_name, phone, email, position, is_active
                FROM users
                WHERE username LIKE ? OR display_name LIKE ? OR email LIKE ?
                ORDER BY created_at DESC
            """, (f"%{kw}%", f"%{kw}%", f"%{kw}%"))
        return self.fetchall("""
            SELECT id, username, display_name, phone, email, position, is_active
            FROM users ORDER BY created_at DESC
        """)

    def add(self, data):
        cnt = self.fetchone("SELECT COUNT(*) FROM users")[0] + 1
        new_id = gen_id(cnt)
        self.execute("""
            INSERT INTO users (id, username, password, display_name, phone, email, position, is_active)
            VALUES (?,?,?,?,?,?,?,?)
        """, (new_id, data["username"], f"hashed_{data['password']}", data["display_name"],
              data["phone"], data["email"], data["position"], 1))
        return new_id

    def set_active(self, uid, active=True):
        self.execute("UPDATE users SET is_active=? WHERE id=?", (1 if active else 0, uid))