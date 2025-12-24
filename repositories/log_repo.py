from .base_repo import BaseRepo

class LogRepo(BaseRepo):
    def add(self, level, user, action, details=""):
        self.execute("INSERT INTO logs (level, user, action, details) VALUES (?,?,?,?)",
                     (level, user, action, details))

    def list(self, limit=200):
        return self.fetchall("SELECT level, user, action, details, timestamp FROM logs ORDER BY id DESC LIMIT ?", (limit,))