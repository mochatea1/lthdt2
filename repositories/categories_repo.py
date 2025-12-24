from .base_repo import BaseRepo
def gen_id(count): return f"CAT{count:05d}"

class CategoriesRepo(BaseRepo):
    def list(self):
        return self.fetchall("SELECT id, display_name, description, parent_id FROM categories ORDER BY id")

    def add(self, data):
        cnt = self.fetchone("SELECT COUNT(*) FROM categories")[0] + 1
        new_id = gen_id(cnt)
        self.execute("""
            INSERT INTO categories (id, display_name, description, parent_id)
            VALUES (?,?,?,?)
        """, (new_id, data["display_name"], data["description"], data["parent_id"]))
        return new_id

    def can_delete(self, cat_id):
        child = self.fetchone("SELECT COUNT(*) FROM categories WHERE parent_id=?", (cat_id,))[0]
        prod = self.fetchone("SELECT COUNT(*) FROM products WHERE category_id=?", (cat_id,))[0]
        return child == 0 and prod == 0

    def delete(self, cat_id):
        if not self.can_delete(cat_id):
            raise ValueError("Không thể xóa category có danh mục con hoặc sản phẩm đang dùng")
        self.execute("DELETE FROM categories WHERE id=?", (cat_id,))