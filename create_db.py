import sqlite3
from pathlib import Path

DB_PATH = Path("database.db")

DDL = [
    "PRAGMA foreign_keys = ON;",
    """
    CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        display_name TEXT NOT NULL,
        phone TEXT NOT NULL,
        email TEXT NOT NULL,
        position TEXT NOT NULL,          -- STAFF | MANAGER
        is_active INTEGER DEFAULT 1,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS categories (
        id TEXT PRIMARY KEY,
        display_name TEXT NOT NULL,
        description TEXT,
        parent_id TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (parent_id) REFERENCES categories(id) ON DELETE RESTRICT
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS calculation_units (
        id TEXT PRIMARY KEY,
        display_name TEXT NOT NULL,
        description TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS suppliers (
        id TEXT PRIMARY KEY,
        company_name TEXT NOT NULL,
        address TEXT NOT NULL,
        note TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS representatives (
        id TEXT PRIMARY KEY,
        supplier_id TEXT NOT NULL,
        name TEXT NOT NULL,
        phone TEXT NOT NULL,
        email TEXT NOT NULL,
        is_primary INTEGER DEFAULT 0,
        FOREIGN KEY (supplier_id) REFERENCES suppliers(id) ON DELETE CASCADE
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS storages (
        id TEXT PRIMARY KEY,
        display_name TEXT NOT NULL,
        location TEXT NOT NULL,
        manager_id TEXT NOT NULL,
        note TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (manager_id) REFERENCES users(id) ON DELETE RESTRICT
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS products (
        id TEXT PRIMARY KEY,
        display_name TEXT NOT NULL,
        calculation_unit_id TEXT NOT NULL,
        supplier_id TEXT NOT NULL,
        specification TEXT NOT NULL,
        category_id TEXT NOT NULL,
        note TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (calculation_unit_id) REFERENCES calculation_units(id) ON DELETE RESTRICT,
        FOREIGN KEY (supplier_id) REFERENCES suppliers(id) ON DELETE RESTRICT,
        FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE RESTRICT
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS inventory (
        id TEXT PRIMARY KEY,
        product_id TEXT NOT NULL,
        storage_id TEXT NOT NULL,
        quantity INTEGER DEFAULT 0,
        minimum_stock INTEGER,
        note TEXT,
        last_updated TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE RESTRICT,
        FOREIGN KEY (storage_id) REFERENCES storages(id) ON DELETE RESTRICT,
        UNIQUE (product_id, storage_id)
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS imports (
        id TEXT PRIMARY KEY,
        supplier_id TEXT NOT NULL,
        storage_id TEXT NOT NULL,
        created_by_id TEXT NOT NULL,
        import_date TEXT DEFAULT CURRENT_TIMESTAMP,
        status TEXT NOT NULL,
        note TEXT,
        approved_by_id TEXT,
        approved_at TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (supplier_id) REFERENCES suppliers(id),
        FOREIGN KEY (storage_id) REFERENCES storages(id),
        FOREIGN KEY (created_by_id) REFERENCES users(id),
        FOREIGN KEY (approved_by_id) REFERENCES users(id)
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS import_details (
        id TEXT PRIMARY KEY,
        import_id TEXT NOT NULL,
        product_id TEXT NOT NULL,
        quantity INTEGER NOT NULL,
        unit_price REAL NOT NULL,
        note TEXT,
        FOREIGN KEY (import_id) REFERENCES imports(id) ON DELETE CASCADE,
        FOREIGN KEY (product_id) REFERENCES products(id)
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS exports (
        id TEXT PRIMARY KEY,
        supplier_id TEXT NOT NULL,
        representative_id TEXT NOT NULL,
        storage_id TEXT NOT NULL,
        delivery_address TEXT NOT NULL,
        created_by_id TEXT NOT NULL,
        export_date TEXT DEFAULT CURRENT_TIMESTAMP,
        status TEXT NOT NULL,
        note TEXT,
        approved_by_id TEXT,
        approved_at TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (supplier_id) REFERENCES suppliers(id),
        FOREIGN KEY (representative_id) REFERENCES representatives(id),
        FOREIGN KEY (storage_id) REFERENCES storages(id),
        FOREIGN KEY (created_by_id) REFERENCES users(id),
        FOREIGN KEY (approved_by_id) REFERENCES users(id)
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS export_details (
        id TEXT PRIMARY KEY,
        export_id TEXT NOT NULL,
        product_id TEXT NOT NULL,
        quantity INTEGER NOT NULL,
        unit_price REAL NOT NULL,
        discount REAL DEFAULT 0,
        note TEXT,
        FOREIGN KEY (export_id) REFERENCES exports(id) ON DELETE CASCADE,
        FOREIGN KEY (product_id) REFERENCES products(id)
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS transfers (
        id TEXT PRIMARY KEY,
        from_storage_id TEXT NOT NULL,
        to_storage_id TEXT NOT NULL,
        created_by_id TEXT NOT NULL,
        transfer_date TEXT DEFAULT CURRENT_TIMESTAMP,
        status TEXT NOT NULL,
        note TEXT,
        approved_by_id TEXT,
        approved_at TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (from_storage_id) REFERENCES storages(id),
        FOREIGN KEY (to_storage_id) REFERENCES storages(id),
        FOREIGN KEY (created_by_id) REFERENCES users(id),
        FOREIGN KEY (approved_by_id) REFERENCES users(id)
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS transfer_details (
        id TEXT PRIMARY KEY,
        transfer_id TEXT NOT NULL,
        product_id TEXT NOT NULL,
        quantity INTEGER NOT NULL,
        note TEXT,
        FOREIGN KEY (transfer_id) REFERENCES transfers(id) ON DELETE CASCADE,
        FOREIGN KEY (product_id) REFERENCES products(id)
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        level TEXT,
        user TEXT,
        action TEXT,
        details TEXT,
        timestamp TEXT DEFAULT CURRENT_TIMESTAMP
    );
    """
]

SEED = [
    ("INSERT OR IGNORE INTO users (id, username, password, display_name, phone, email, position, is_active) VALUES (?,?,?,?,?,?,?,?)",
     ("U000001", "admin", "hashed_admin123", "Quản lý kho", "0912345678", "admin@example.com", "MANAGER", 1)),
    ("INSERT OR IGNORE INTO users (id, username, password, display_name, phone, email, position, is_active) VALUES (?,?,?,?,?,?,?,?)",
     ("U000002", "staff", "hashed_staff123", "Nhân viên kho", "0987654321", "staff@example.com", "STAFF", 1)),
    ("INSERT OR IGNORE INTO categories (id, display_name, description, parent_id) VALUES (?,?,?,?)",
     ("CAT00001", "Bàn ghế", "Nội thất bàn ghế", None)),
    ("INSERT OR IGNORE INTO categories (id, display_name, description, parent_id) VALUES (?,?,?,?)",
     ("CAT00002", "Tủ kệ", "Nội thất tủ kệ", None)),
    ("INSERT OR IGNORE INTO calculation_units (id, display_name, description) VALUES (?,?,?)",
     ("C000001", "Cái", "")),
    ("INSERT OR IGNORE INTO calculation_units (id, display_name, description) VALUES (?,?,?)",
     ("C000002", "Bộ", "")),
    ("INSERT OR IGNORE INTO suppliers (id, company_name, address, note) VALUES (?,?,?,?)",
     ("S00001", "Nội thất ABC", "12 Nguyễn Trãi, Q1, TP.HCM", "")),
    ("INSERT OR IGNORE INTO representatives (id, supplier_id, name, phone, email, is_primary) VALUES (?,?,?,?,?,?)",
     ("R000001", "S00001", "Anh Tuấn", "0909998888", "tuan@abc.com", 1)),
    ("INSERT OR IGNORE INTO storages (id, display_name, location, manager_id, note) VALUES (?,?,?,?,?)",
     ("ST00001", "Kho Trung tâm", "KCN Tân Bình", "U000001", "")),
    ("INSERT OR IGNORE INTO products (id, display_name, calculation_unit_id, supplier_id, specification, category_id, note) VALUES (?,?,?,?,?,?,?)",
     ("P00001", "Ghế gỗ sồi", "C000001", "S00001", "Ghế gỗ sồi tự nhiên", "CAT00001", "")),
    ("INSERT OR IGNORE INTO products (id, display_name, calculation_unit_id, supplier_id, specification, category_id, note) VALUES (?,?,?,?,?,?,?)",
     ("P00002", "Bàn ăn 6 ghế", "C000002", "S00001", "Bàn ăn kèm 6 ghế", "CAT00001", "")),
    ("INSERT OR IGNORE INTO inventory (id, product_id, storage_id, quantity, minimum_stock, note) VALUES (?,?,?,?,?,?)",
     ("INV000001", "P00001", "ST00001", 20, 5, "")),
    ("INSERT OR IGNORE INTO inventory (id, product_id, storage_id, quantity, minimum_stock, note) VALUES (?,?,?,?,?,?)",
     ("INV000002", "P00002", "ST00001", 10, 3, ""))
]

def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    cur = conn.cursor()
    for stmt in DDL:
        cur.executescript(stmt)
    for sql, params in SEED:
        cur.execute(sql, params)
    conn.commit()
    conn.close()
    print("Database initialized at", DB_PATH.resolve())

if __name__ == "__main__":
    init_db()