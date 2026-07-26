import os
import sqlite3
import re
import datetime

# Variable to track if we are using SQLite fallback
is_sqlite_fallback = True
mysql_conn_error = None

def get_laravel_db_config():
    """
    Read database credentials from laravel .env file in syila_buah.
    """
    config = {
        'DB_CONNECTION': 'mysql',
        'DB_HOST': '127.0.0.1',
        'DB_PORT': '3306',
        'DB_DATABASE': 'SyilaBuah',
        'DB_USERNAME': 'root',
        'DB_PASSWORD': ''
    }
    
    env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'syila_buah', '.env')
    if os.path.exists(env_path):
        try:
            with open(env_path, 'r') as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith('#'):
                        continue
                    parts = line.split('=', 1)
                    if len(parts) == 2:
                        key, val = parts[0].strip(), parts[1].strip()
                        # strip quotes
                        val = re.sub(r'^["\']|["\']$', '', val)
                        if key in config:
                            config[key] = val
        except Exception:
            pass
            
    return config

def get_connection():
    """
    Connect to local sqlite3 db in syila_gui folder.
    """
    global is_sqlite_fallback
    is_sqlite_fallback = True
    sqlite_db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'syila_cashier.db')
    conn = sqlite3.connect(sqlite_db_path)
    # Return cursor with dict-like row factory
    conn.row_factory = sqlite3.Row
    return conn

def initialize_database():
    """
    If using SQLite fallback, ensure tables exist and seed default categories & products.
    """
    conn = get_connection()
    if not is_sqlite_fallback:
        conn.close()
        return
        
    cursor = conn.cursor()
    
    # Create tables if not exists
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name VARCHAR(255) NOT NULL,
        email VARCHAR(255) UNIQUE NOT NULL,
        phone VARCHAR(30),
        address TEXT,
        password VARCHAR(255) NOT NULL,
        role VARCHAR(50) DEFAULT 'customer',
        status VARCHAR(20) DEFAULT 'aktif',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS categories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name VARCHAR(255) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        category_id INTEGER NOT NULL,
        name VARCHAR(255) NOT NULL,
        image VARCHAR(255),
        description TEXT,
        price DECIMAL(12, 2) NOT NULL,
        unit VARCHAR(50) NOT NULL,
        stock INTEGER DEFAULT 0,
        status VARCHAR(20) DEFAULT 'aktif',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        customer_name VARCHAR(255),
        invoice_no VARCHAR(255) UNIQUE NOT NULL,
        shipping_address TEXT NOT NULL,
        shipping_method VARCHAR(50) NOT NULL,
        shipping_cost DECIMAL(12, 2) NOT NULL,
        subtotal DECIMAL(12, 2) NOT NULL,
        total DECIMAL(12, 2) NOT NULL,
        status VARCHAR(50) DEFAULT 'Selesai',
        notes TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS order_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        qty INTEGER NOT NULL,
        price DECIMAL(12, 2) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
        FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS payments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER NOT NULL,
        method VARCHAR(50) NOT NULL,
        proof_of_payment VARCHAR(255),
        payment_status VARCHAR(50) DEFAULT 'Lunas',
        payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS stock_histories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id INTEGER NOT NULL,
        reference_id INTEGER,
        reference_type VARCHAR(50),
        qty INTEGER NOT NULL,
        transaction_type VARCHAR(50) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
    )
    """)
    
    # Dynamic schema upgrades
    # 1. users table new columns
    cursor.execute("PRAGMA table_info(users)")
    cols = [r[1] for r in cursor.fetchall()]
    if 'member_points' not in cols:
        cursor.execute("ALTER TABLE users ADD COLUMN member_points INTEGER DEFAULT 0")
    if 'points_reset_at' not in cols:
        cursor.execute("ALTER TABLE users ADD COLUMN points_reset_at TIMESTAMP")
    if 'member_type' not in cols:
        cursor.execute("ALTER TABLE users ADD COLUMN member_type VARCHAR(50) DEFAULT 'biasa'")
    if 'member_registered_at' not in cols:
        cursor.execute("ALTER TABLE users ADD COLUMN member_registered_at TIMESTAMP")
    if 'last_shopping_at' not in cols:
        cursor.execute("ALTER TABLE users ADD COLUMN last_shopping_at TIMESTAMP")

    # 2. orders table new columns
    cursor.execute("PRAGMA table_info(orders)")
    cols = [r[1] for r in cursor.fetchall()]
    if 'return_reason' not in cols:
        cursor.execute("ALTER TABLE orders ADD COLUMN return_reason TEXT")
    if 'refund_amount' not in cols:
        cursor.execute("ALTER TABLE orders ADD COLUMN refund_amount DECIMAL(12,2)")
    if 'customer_name' not in cols:
        cursor.execute("ALTER TABLE orders ADD COLUMN customer_name VARCHAR(255)")

    # 3. member_registrations table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS member_registrations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        amount DECIMAL(12, 2) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )
    """)
    
    # Dynamic database upgrade: ensure Pelanggan Umum exists, and update seeded customers to be members
    cursor.execute("SELECT COUNT(*) FROM users WHERE name = 'Pelanggan Umum'")
    if cursor.fetchone()[0] == 0:
        cursor.execute("""
            INSERT INTO users (name, email, phone, address, password, role, status, member_type) 
            VALUES ('Pelanggan Umum', 'umum@syila.com', '', '', '', 'customer', 'aktif', 'biasa')
        """)
        
    cursor.execute("""
        UPDATE users 
        SET member_type = 'member', member_registered_at = CURRENT_TIMESTAMP
        WHERE role = 'customer' AND (member_type = 'biasa' OR member_type IS NULL) AND name != 'Pelanggan Umum'
    """)
    conn.commit()
    
    # Check if we need to seed
    cursor.execute("SELECT COUNT(*) FROM users WHERE email IN ('kasir@syila.com', 'admin@syila.com')")
    if cursor.fetchone()[0] == 0:
        # Seed users (1 admin, 1 cashier, 3 customers)
        import hashlib
        # We can just store plaintext or md5/sha256 since this is for local testing. We'll support plaintext matching in models for simplicity
        cursor.execute("""
        INSERT INTO users (name, email, phone, address, password, role, status) VALUES
        ('Syila Kasir', 'kasir@syila.com', '081234567890', 'Bandung', 'kasir123', 'kasir', 'aktif'),
        ('Syila Admin', 'admin@syila.com', '081234567890', 'Bandung', 'admin', 'admin', 'aktif'),
        ('Rina Kartika', 'rina@email.com', '081298765432', 'Jl. Melati No. 12, Bandung', 'pelanggan123', 'customer', 'aktif'),
        ('Budi Santoso', 'budi@email.com', '085678901234', 'Jl. Cempaka No. 5, Bogor', 'pelanggan123', 'customer', 'aktif'),
        ('Siti Nurhaliza', 'siti@email.com', '081233445566', 'Jl. Anggrek No. 8, Jakarta', 'pelanggan123', 'customer', 'aktif')
        """)
        
        # Seed categories
        cursor.execute("INSERT INTO categories (id, name) VALUES (1, 'Buah Lokal')")
        cursor.execute("INSERT INTO categories (id, name) VALUES (2, 'Buah Impor')")
        cursor.execute("INSERT INTO categories (id, name) VALUES (3, 'Buah Potong')")
        cursor.execute("INSERT INTO categories (id, name) VALUES (4, 'Parsel Buah')")
        
        # Seed products
        products_data = [
            (1, 'Apel Fuji', 35000, 'Kg', 150, 'Apel Fuji segar berkualitas premium. Rasa manis segar, renyah.'),
            (2, 'Jeruk Pontianak', 25000, 'Kg', 200, 'Jeruk Pontianak asli produk lokal unggulan. Rasa manis sedikit asam.'),
            (1, 'Mangga Harum Manis', 28000, 'Kg', 120, 'Mangga Harum Manis pilihan dari Probolinggo. Manis dan harum.'),
            (1, 'Pisang Cavendish', 18000, 'Sisir', 80, 'Pisang Cavendish matang sempurna. Rasa manis lembut.'),
            (1, 'Alpukat Mentega', 32000, 'Kg', 90, 'Alpukat mentega Jawa premium. Daging buah lembut dan creamy.'),
            (2, 'Anggur Merah', 65000, 'Kg', 35, 'Anggur merah impor premium. Biji kecil, rasa manis segar.'),
            (1, 'Semangka Merah', 12000, 'Kg', 45, 'Semangka merah segar berair tinggi. Sangat menyegarkan.'),
            (1, 'Melon Hijau', 22000, 'Buah', 60, 'Melon hijau manis dan segar. Daging buah lunak.'),
            (1, 'Pepaya California', 15000, 'Kg', 110, 'Pepaya California manis dan lembut. Baik untuk pencernaan.'),
            (1, 'Buah Naga Merah', 38000, 'Kg', 40, 'Buah naga merah segar. Manis lembut, kaya antioksidan.'),
            (1, 'Nanas Madu', 20000, 'Buah', 75, 'Nanas madu Subang terkenal. Sangat manis.'),
            (2, 'Stroberi', 45000, 'Pack', 55, 'Stroberi segar berkualitas tinggi. Per pack 250gr.')
        ]
        
        for cat_id, name, price, unit, stock, desc in products_data:
            cursor.execute("""
            INSERT INTO products (category_id, name, price, unit, stock, description, status)
            VALUES (?, ?, ?, ?, ?, ?, 'aktif')
            """, (cat_id, name, price, unit, stock, desc))
            
            prod_id = cursor.lastrowid
            cursor.execute("""
            INSERT INTO stock_histories (product_id, reference_id, reference_type, qty, transaction_type)
            VALUES (?, 0, 'StockEntry', ?, 'Stok Masuk')
            """, (prod_id, stock))
            
        conn.commit()
        
    conn.close()
