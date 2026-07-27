import datetime
import random
from models.database import get_connection, is_sqlite_fallback

try:
    import bcrypt
    def verify_password(plain, hashed):
        try:
            # Laravel uses $2y$, python-bcrypt needs $2b$ or $2a$
            h = hashed.replace('$2y$', '$2b$')
            return bcrypt.checkpw(plain.encode('utf-8'), h.encode('utf-8'))
        except Exception:
            return plain == hashed
except ImportError:
    def verify_password(plain, hashed):
        # Plain text check fallback
        return plain == hashed or hashed == plain

def authenticate(email, password):
    """
    Authenticate user by email and password.
    Returns user dict if valid, else None.
    """
    conn = get_connection()
    cursor = conn.cursor()
    try:
        if is_sqlite_fallback:
            cursor.execute("SELECT * FROM users WHERE email = ? AND status = 'aktif'", (email,))
        else:
            cursor.execute("SELECT * FROM users WHERE email = %s AND status = 'aktif'", (email,))
            
        row = cursor.fetchone()
        if row:
            # convert to dict
            user = dict(row)
            if verify_password(password, user['password']):
                return user
    except Exception as e:
        print("Auth error:", e)
    finally:
        conn.close()
    return None

def get_categories():
    conn = get_connection()
    cursor = conn.cursor()
    categories = []
    try:
        cursor.execute("SELECT * FROM categories ORDER BY name ASC")
        categories = [dict(row) for row in cursor.fetchall()]
    except Exception as e:
        print("get_categories error:", e)
    finally:
        conn.close()
    return categories

def get_active_products(search_query="", category_id=None):
    conn = get_connection()
    cursor = conn.cursor()
    products = []
    try:
        query = "SELECT p.*, c.name as category_name FROM products p JOIN categories c ON p.category_id = c.id WHERE p.status = 'aktif'"
        params = []
        
        if category_id and category_id != "Semua":
            query += " AND p.category_id = ?" if is_sqlite_fallback else " AND p.category_id = %s"
            params.append(category_id)
            
        if search_query:
            query += " AND p.name LIKE ?" if is_sqlite_fallback else " AND p.name LIKE %s"
            params.append(f"%{search_query}%")
            
        query += " ORDER BY p.name ASC"
        
        if is_sqlite_fallback:
            cursor.execute(query, params)
        else:
            # Replace ? with %s for MySQL if query wasn't built correctly
            query = query.replace('?', '%s')
            cursor.execute(query, params)
            
        products = [dict(row) for row in cursor.fetchall()]
    except Exception as e:
        print("get_active_products error:", e)
    finally:
        conn.close()
    return products

def get_customers():
    conn = get_connection()
    cursor = conn.cursor()
    customers = []
    try:
        if is_sqlite_fallback:
            cursor.execute("SELECT * FROM users WHERE role IN ('customer', 'pelanggan') AND status = 'aktif' ORDER BY name ASC")
        else:
            cursor.execute("SELECT * FROM users WHERE role IN ('customer', 'pelanggan', 'user') AND status = 'aktif' ORDER BY name ASC")
        customers = [dict(row) for row in cursor.fetchall()]
    except Exception as e:
        print("get_customers error:", e)
    finally:
        conn.close()
    return customers

def create_order(customer_user_id, customer_name, shipping_address, shipping_method, shipping_cost, cart_items, payment_method, notes=""):
    """
    Creates a new transaction.
    cart_items is a list of dicts: [{'product_id': 1, 'qty': 2, 'price': 35000}]
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        # Fetch customer details to check member_type and points
        cursor.execute("SELECT member_type, member_points, status FROM users WHERE id = ?", (customer_user_id,))
        cust_row = cursor.fetchone()
        
        member_type = 'biasa'
        current_points = 0
        is_active_member = True
        
        if cust_row:
            cust_dict = dict(cust_row)
            member_type = cust_dict.get('member_type', 'biasa')
            current_points = cust_dict.get('member_points', 0)
            if cust_dict.get('status') == 'tidak aktif':
                is_active_member = False
                
        # 1. Generate Invoice No (SB-YYMMDD-XXXX)
        today_str = datetime.datetime.now().strftime("%y%m%d")
        prefix = f"SB-{today_str}-"
        
        cursor.execute("SELECT invoice_no FROM orders WHERE invoice_no LIKE ? ORDER BY id DESC LIMIT 1", (f"{prefix}%",))
        last_row = cursor.fetchone()
        seq = 1
        if last_row:
            last_inv = last_row['invoice_no']
            try:
                seq = int(last_inv.split('-')[-1]) + 1
            except Exception:
                seq = random.randint(100, 999)
                
        invoice_no = f"{prefix}{seq:03d}"
        
        # menghitung subtotal
        raw_subtotal = sum(item['qty'] * item['price'] for item in cart_items)
        
        # menghitung diskon
        discount_percent = 0
        points_used = 0
        points_earned = 0
        
        # Biasa (default): diskon 2% per 100.000 belanja
        if member_type == 'biasa':
            discount_percent = int(raw_subtotal // 100000) * 2
            
        # Member: diskon 1% per 2 poin (misal 10 poin = 5%), poin dipakai kelipatan 2
        elif member_type == 'member' and is_active_member:
            usable_pairs = current_points // 2         # setiap 2 poin = 1% diskon
            discount_percent = usable_pairs             # 1% per pasang
            points_used = usable_pairs * 2              # poin yang dipakai = pasang × 2
            
        # Limit discount
        if discount_percent > 100:
            discount_percent = 100
            
        discount_amount = (raw_subtotal * discount_percent) / 100
        subtotal = raw_subtotal - discount_amount
        total = subtotal + shipping_cost
        
        now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        if member_type == 'member' and is_active_member:
            # Earn 1 point per Rp 20.000 spent (based on subtotal after discount)
            points_earned = int(subtotal // 20000)
            # New points = remaining (after deducting used) + newly earned
            new_points = (current_points - points_used) + points_earned
            if new_points < 0:
                new_points = 0
            cursor.execute(
                "UPDATE users SET member_points = ?, last_shopping_at = ? WHERE id = ?",
                (new_points, now_str, customer_user_id)
            )
        else:
            # Still update last_shopping_at so we can track activity for all customers
            cursor.execute(
                "UPDATE users SET last_shopping_at = ? WHERE id = ? AND id > 0",
                (now_str, customer_user_id)
            )
            
        status = "Selesai"
        
        # Insert Order (store discount_amount and details in notes)
        order_notes = f"Diskon: {discount_percent}% (Rp {discount_amount:,.0f}). " + notes
        if member_type == 'member' and is_active_member:
            order_notes += f" | Poin digunakan: {points_used}, didapat: {points_earned}"
            
        cursor.execute("""
        INSERT INTO orders (user_id, customer_name, invoice_no, shipping_address, shipping_method, shipping_cost, subtotal, total, status, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (customer_user_id, customer_name, invoice_no, shipping_address, shipping_method, shipping_cost, subtotal, total, status, order_notes))
        order_id = cursor.lastrowid
            
        # Insert Items & update stock
        for item in cart_items:
            cursor.execute("""
            INSERT INTO order_items (order_id, product_id, qty, price)
            VALUES (?, ?, ?, ?)
            """, (order_id, item['product_id'], item['qty'], item['price']))
                
            # Reduce product stock
            cursor.execute("UPDATE products SET stock = stock - ? WHERE id = ?", (item['qty'], item['product_id']))
                
            # Stock history log
            cursor.execute("""
            INSERT INTO stock_histories (product_id, reference_id, reference_type, qty, transaction_type)
            VALUES (?, ?, 'Order', ?, 'Checkout')
            """, (item['product_id'], order_id, -item['qty']))
                
        # Insert Payment
        pay_status = "Lunas"
        cursor.execute("""
        INSERT INTO payments (order_id, method, payment_status, payment_date)
        VALUES (?, ?, ?, CURRENT_TIMESTAMP)
        """, (order_id, payment_method, pay_status))
            
        conn.commit()
        return True, invoice_no, total
        
    except Exception as e:
        conn.rollback()
        print("create_order error:", e)
        return False, str(e), 0
    finally:
        conn.close()

def get_order_history(search_query="", status_filter="Semua"):
    conn = get_connection()
    cursor = conn.cursor()
    orders = []
    try:
        query = """
        SELECT o.*, COALESCE(o.customer_name, u.name, 'Pelanggan Umum') as customer_name, p.method as payment_method, p.payment_status
        FROM orders o
        LEFT JOIN users u ON o.user_id = u.id
        LEFT JOIN payments p ON o.id = p.order_id
        WHERE 1=1
        """
        params = []
        
        if status_filter and status_filter != "Semua":
            query += " AND o.status = ?" if is_sqlite_fallback else " AND o.status = %s"
            params.append(status_filter)
            
        if search_query:
            query += " AND (o.invoice_no LIKE ? OR COALESCE(o.customer_name, u.name) LIKE ?)" if is_sqlite_fallback else " AND (o.invoice_no LIKE %s OR COALESCE(o.customer_name, u.name) LIKE %s)"
            params.append(f"%{search_query}%")
            params.append(f"%{search_query}%")
            
        query += " ORDER BY o.created_at DESC"
        
        if is_sqlite_fallback:
            cursor.execute(query, params)
        else:
            query = query.replace('?', '%s')
            cursor.execute(query, params)
            
        orders = [dict(row) for row in cursor.fetchall()]
    except Exception as e:
        print("get_order_history error:", e)
    finally:
        conn.close()
    return orders

def get_order_details(invoice_no):
    conn = get_connection()
    cursor = conn.cursor()
    order = None
    items = []
    try:
        # Get order header
        if is_sqlite_fallback:
            cursor.execute("""
            SELECT o.*, u.name as customer_name, u.phone as customer_phone, p.method as payment_method, p.payment_status
            FROM orders o
            JOIN users u ON o.user_id = u.id
            LEFT JOIN payments p ON o.id = p.order_id
            WHERE o.invoice_no = ?
            """, (invoice_no,))
        else:
            cursor.execute("""
            SELECT o.*, u.name as customer_name, u.phone as customer_phone, p.method as payment_method, p.payment_status
            FROM orders o
            JOIN users u ON o.user_id = u.id
            LEFT JOIN payments p ON o.id = p.order_id
            WHERE o.invoice_no = %s
            """, (invoice_no,))
            
        row = cursor.fetchone()
        if row:
            order = dict(row)
            
            # Get order items
            if is_sqlite_fallback:
                cursor.execute("""
                SELECT oi.*, p.name as product_name, p.unit
                FROM order_items oi
                JOIN products p ON oi.product_id = p.id
                WHERE oi.order_id = ?
                """, (order['id'],))
            else:
                cursor.execute("""
                SELECT oi.*, p.name as product_name, p.unit
                FROM order_items oi
                JOIN products p ON oi.product_id = p.id
                WHERE oi.order_id = %s
                """, (order['id'],))
            items = [dict(r) for r in cursor.fetchall()]
            
    except Exception as e:
        print("get_order_details error:", e)
    finally:
        conn.close()
    return order, items

def get_stock_status(sort_by='stock'):
    conn = get_connection()
    cursor = conn.cursor()
    products = []
    try:
        order_clause = "p.stock ASC, p.name ASC"
        if sort_by == 'id':
            order_clause = "p.id ASC"
        elif sort_by == 'stock':
            order_clause = "p.stock ASC"
            
        cursor.execute(f"""
        SELECT p.*, c.name as category_name 
        FROM products p 
        JOIN categories c ON p.category_id = c.id 
        ORDER BY {order_clause}
        """)
        products = [dict(row) for row in cursor.fetchall()]
    except Exception as e:
        print("get_stock_status error:", e)
    finally:
        conn.close()
    return products

def get_daily_stats():
    """
    Get summary stats for today's cashier dashboard:
    Total Revenue today, Total transactions today, items sold today.
    """
    conn = get_connection()
    cursor = conn.cursor()
    stats = {'revenue': 0, 'orders': 0, 'items_sold': 0}
    try:
        today_start = datetime.datetime.now().strftime("%Y-%m-%d 00:00:00")
        today_end = datetime.datetime.now().strftime("%Y-%m-%d 23:59:59")
        
        # Total revenue
        if is_sqlite_fallback:
            cursor.execute("SELECT SUM(total) FROM orders WHERE created_at BETWEEN ? AND ? AND status != 'Dibatalkan'", (today_start, today_end))
        else:
            cursor.execute("SELECT SUM(total) FROM orders WHERE created_at BETWEEN %s AND %s AND status != 'Dibatalkan'", (today_start, today_end))
        row = cursor.fetchone()
        if row and row[0]:
            stats['revenue'] = float(row[0])
            
        # Total transactions count
        if is_sqlite_fallback:
            cursor.execute("SELECT COUNT(*) FROM orders WHERE created_at BETWEEN ? AND ?", (today_start, today_end))
        else:
            cursor.execute("SELECT COUNT(*) FROM orders WHERE created_at BETWEEN %s AND %s", (today_start, today_end))
        row = cursor.fetchone()
        if row:
            stats['orders'] = row[0]
            
        # Total items sold
        if is_sqlite_fallback:
            cursor.execute("""
            SELECT SUM(oi.qty) 
            FROM order_items oi
            JOIN orders o ON oi.order_id = o.id
            WHERE o.created_at BETWEEN ? AND ? AND o.status != 'Dibatalkan'
            """, (today_start, today_end))
        else:
            cursor.execute("""
            SELECT SUM(oi.qty) 
            FROM order_items oi
            JOIN orders o ON oi.order_id = o.id
            WHERE o.created_at BETWEEN %s AND %s AND o.status != 'Dibatalkan'
            """, (today_start, today_end))
        row = cursor.fetchone()
        if row and row[0]:
            stats['items_sold'] = int(row[0])
            
    except Exception as e:
        print("get_daily_stats error:", e)
    finally:
        conn.close()
    return stats

def get_upcoming_sunday():
    now = datetime.datetime.now()
    days_until_sunday = (6 - now.weekday()) % 7
    if days_until_sunday == 0:
        days_until_sunday = 7
    sunday = now + datetime.timedelta(days=days_until_sunday)
    return sunday.replace(hour=23, minute=59, second=59, microsecond=0)

def get_member_by_id(member_id):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT * FROM users 
            WHERE (id = ? OR phone = ? OR email = ?) AND role = 'customer' AND member_type = 'member'
        """, (member_id, member_id, member_id))
        row = cursor.fetchone()
        if row:
            member = dict(row)
            now = datetime.datetime.now()
            
            # Check weekly reset
            reset_str = member.get('points_reset_at')
            need_reset = False
            if reset_str:
                try:
                    reset_dt = datetime.datetime.strptime(reset_str.split('.')[0], "%Y-%m-%d %H:%M:%S")
                    if now > reset_dt:
                        need_reset = True
                except Exception:
                    need_reset = True
            else:
                need_reset = True
                
            if need_reset:
                next_reset = get_upcoming_sunday().strftime("%Y-%m-%d %H:%M:%S")
                cursor.execute("UPDATE users SET member_points = 0, points_reset_at = ? WHERE id = ?", (next_reset, member['id']))
                conn.commit()
                member['member_points'] = 0
                member['points_reset_at'] = next_reset
                
            # Check 2 months inactivity
            last_shop = member.get('last_shopping_at')
            reg_at = member.get('member_registered_at')
            ref_date_str = last_shop if last_shop else reg_at
            if ref_date_str:
                try:
                    ref_dt = datetime.datetime.strptime(ref_date_str.split('.')[0], "%Y-%m-%d %H:%M:%S")
                    if (now - ref_dt).days > 60:
                        cursor.execute("UPDATE users SET status = 'tidak aktif' WHERE id = ?", (member['id'],))
                        conn.commit()
                        member['status'] = 'tidak aktif'
                except Exception:
                    pass
                    
            # Get count of shopping this month
            current_month = now.strftime("%Y-%m")
            cursor.execute("""
                SELECT COUNT(*) FROM orders 
                WHERE user_id = ? AND strftime('%Y-%m', created_at) = ? AND status != 'Dibatalkan'
            """, (member['id'], current_month))
            member['month_orders_count'] = cursor.fetchone()[0]
            
            return member
    except Exception as e:
        print("get_member_by_id error:", e)
    finally:
        conn.close()
    return None

def register_member(name, email, phone, address, password="member123"):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        next_reset = get_upcoming_sunday().strftime("%Y-%m-%d %H:%M:%S")
        
        cursor.execute("""
            INSERT INTO users (name, email, phone, address, password, role, status, member_type, member_points, points_reset_at, member_registered_at)
            VALUES (?, ?, ?, ?, ?, 'customer', 'aktif', 'member', 0, ?, ?)
        """, (name, email, phone, address, password, next_reset, now_str))
        
        member_id = cursor.lastrowid
        
        # Charge Rp 10.000 fee
        cursor.execute("""
            INSERT INTO member_registrations (user_id, amount, created_at)
            VALUES (?, 10000.0, ?)
        """, (member_id, now_str))
        
        conn.commit()
        return True, member_id
    except Exception as e:
        conn.rollback()
        print("register_member error:", e)
        return False, str(e)
    finally:
        conn.close()

def get_members():
    conn = get_connection()
    cursor = conn.cursor()
    members = []
    try:
        cursor.execute("SELECT * FROM users WHERE role = 'customer' AND member_type = 'member' ORDER BY name ASC")
        rows = cursor.fetchall()
        for r in rows:
            m = dict(r)
            updated_m = get_member_by_id(m['id'])
            if updated_m:
                members.append(updated_m)
            else:
                members.append(m)
    except Exception as e:
        print("get_members error:", e)
    finally:
        conn.close()
    return members

def get_cashiers():
    conn = get_connection()
    cursor = conn.cursor()
    cashiers = []
    try:
        cursor.execute("SELECT * FROM users WHERE role = 'kasir' ORDER BY name ASC")
        cashiers = [dict(row) for row in cursor.fetchall()]
    except Exception as e:
        print("get_cashiers error:", e)
    finally:
        conn.close()
    return cashiers

def create_user(name, email, phone, address, password, role, member_type='biasa'):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        next_reset = get_upcoming_sunday().strftime("%Y-%m-%d %H:%M:%S")
        
        cursor.execute("""
            INSERT INTO users (name, email, phone, address, password, role, status, member_type, member_points, points_reset_at, member_registered_at)
            VALUES (?, ?, ?, ?, ?, ?, 'aktif', ?, 0, ?, ?)
        """, (name, email, phone, address, password, role, member_type, next_reset, now_str))
        
        user_id = cursor.lastrowid
        
        if role == 'customer' and member_type == 'member':
            cursor.execute("""
                INSERT INTO member_registrations (user_id, amount, created_at)
                VALUES (?, 10000.0, ?)
            """, (user_id, now_str))
            
        conn.commit()
        return True, user_id
    except Exception as e:
        conn.rollback()
        print("create_user error:", e)
        return False, str(e)
    finally:
        conn.close()

def update_user(user_id, name, email, phone, address, role, member_type, status, member_points=None):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        if member_points is not None:
            cursor.execute("""
                UPDATE users 
                SET name=?, email=?, phone=?, address=?, role=?, member_type=?, status=?, member_points=?, updated_at=CURRENT_TIMESTAMP
                WHERE id=?
            """, (name, email, phone, address, role, member_type, status, member_points, user_id))
        else:
            cursor.execute("""
                UPDATE users 
                SET name=?, email=?, phone=?, address=?, role=?, member_type=?, status=?, updated_at=CURRENT_TIMESTAMP
                WHERE id=?
            """, (name, email, phone, address, role, member_type, status, user_id))
        conn.commit()
        return True, "User updated successfully."
    except Exception as e:
        conn.rollback()
        print("update_user error:", e)
        return False, str(e)
    finally:
        conn.close()

def delete_user(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM users WHERE id=?", (user_id,))
        conn.commit()
        return True, "User deleted successfully."
    except Exception as e:
        conn.rollback()
        print("delete_user error:", e)
        return False, str(e)
    finally:
        conn.close()

# Product CRUD
def create_product(category_id, name, price, unit, stock, description):
    # Validasi input
    if not name.strip():
        return False, "Nama produk tidak boleh kosong."

    if category_id is None:
        return False, "Kategori harus dipilih."

    try:
        price = float(price)
        stock = int(stock)
    except ValueError:
        return False, "Harga atau stok tidak valid."

    if price <= 0:
        return False, "Harga produk harus lebih dari 0."

    if stock < 0:
        return False, "Stok tidak boleh bernilai negatif."

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO products
            (category_id, name, price, unit, stock, description, status)
            VALUES (?, ?, ?, ?, ?, ?, 'aktif')
        """, (category_id, name, price, unit, stock, description))

        prod_id = cursor.lastrowid

        # Simpan riwayat stok hanya jika stok awal > 0
        if stock > 0:
            cursor.execute("""
                INSERT INTO stock_histories
                (product_id, reference_id, reference_type, qty, transaction_type)
                VALUES (?, ?, ?, ?, ?)
            """, (
                prod_id,
                0,
                'StockAdjustment',
                stock,
                'Stok Masuk'
            ))

        conn.commit()
        return True, prod_id

    except Exception as e:
        conn.rollback()
        print("create_product error:", e)
        return False, str(e)

    finally:
        conn.close()

def update_product(product_id, category_id, name, price, unit, stock, description, status):
    # Validasi input
    if not name.strip():
        return False, "Nama produk tidak boleh kosong."

    try:
        price = float(price)
        stock = int(stock)
    except ValueError:
        return False, "Harga atau stok tidak valid."

    if price <= 0:
        return False, "Harga produk harus lebih dari 0."

    if stock < 0:
        return False, "Stok tidak boleh negatif."

    conn = get_connection()
    cursor = conn.cursor()

    try:
        # Ambil stok lama
        cursor.execute(
            "SELECT stock FROM products WHERE id=?",
            (product_id,)
        )

        row = cursor.fetchone()

        if row is None:
            return False, "Produk tidak ditemukan."

        old_stock = row[0]

        # Update produk
        cursor.execute("""
            UPDATE products
            SET category_id=?, name=?, price=?, unit=?, stock=?, description=?, status=?, updated_at=CURRENT_TIMESTAMP WHERE id=?
            """, ( category_id, name, price, unit, stock, description, status, product_id))

        # Catat perubahan stok
        diff = stock - old_stock

        if diff != 0:
            tx_type = "Stok Masuk" if diff > 0 else "Stok Keluar"

            cursor.execute("""
                INSERT INTO stock_histories (product_id, reference_id, reference_type, qty, transaction_type)
                VALUES (?, ?, ?, ?, ?)
            """, (product_id, 0, 'StockAdjustment', abs(diff), tx_type))

        conn.commit()
        return True, "Produk berhasil diperbarui."

    except Exception as e:
        conn.rollback()
        print("update_product error:", e)
        return False, str(e)

    finally:
        conn.close()

def delete_product(product_id):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM products WHERE id=?", (product_id,))
        conn.commit()
        return True, "Product deleted successfully."
    except Exception as e:
        conn.rollback()
        print("delete_product error:", e)
        return False, str(e)
    finally:
        conn.close()

def return_order(invoice_no, reason, refund_amount):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id, status FROM orders WHERE invoice_no=?", (invoice_no,))
        row = cursor.fetchone()
        if not row:
            return False, "Order not found."
            
        order_id = row['id']
        if row['status'] == 'Dibatalkan':
            return False, "Order has already been returned/canceled."
            
        cursor.execute("""
            UPDATE orders 
            SET status='Dibatalkan', return_reason=?, refund_amount=?, updated_at=CURRENT_TIMESTAMP
            WHERE id=?
        """, (reason, refund_amount, order_id))
        
        cursor.execute("SELECT product_id, qty FROM order_items WHERE order_id=?", (order_id,))
        items = cursor.fetchall()
        for item in items:
            prod_id = item['product_id']
            qty = item['qty']
            
            cursor.execute("UPDATE products SET stock = stock + ? WHERE id = ?", (qty, prod_id))
            
            cursor.execute("""
                INSERT INTO stock_histories (product_id, reference_id, reference_type, qty, transaction_type)
                VALUES (?, ?, 'Return', ?, 'Stok Masuk')
            """, (prod_id, order_id, qty))
            
        conn.commit()
        return True, "Order successfully returned and stock restored."
    except Exception as e:
        conn.rollback()
        print("return_order error:", e)
        return False, str(e)
    finally:
        conn.close()

def get_stock_histories():
    conn = get_connection()
    cursor = conn.cursor()
    histories = []
    try:
        cursor.execute("""
            SELECT sh.*, p.name as product_name, p.unit 
            FROM stock_histories sh 
            JOIN products p ON sh.product_id = p.id 
            ORDER BY sh.created_at DESC
        """)
        histories = [dict(row) for row in cursor.fetchall()]
    except Exception as e:
        print("get_stock_histories error:", e)
    finally:
        conn.close()
    return histories

def get_member_reports():
    conn = get_connection()
    cursor = conn.cursor()
    reports = {
        'new_members_count': 0,
        'new_members': [],
        'active_members_count': 0,
        'active_members': [],
        'registration_revenue': 0.0
    }
    try:
        current_month = datetime.datetime.now().strftime("%Y-%m")
        
        cursor.execute("""
            SELECT * FROM users 
            WHERE role = 'customer' AND member_type = 'member' AND strftime('%Y-%m', member_registered_at) = ?
        """, (current_month,))
        reports['new_members'] = [dict(row) for row in cursor.fetchall()]
        reports['new_members_count'] = len(reports['new_members'])
        
        cursor.execute("""
            SELECT * FROM users 
            WHERE role = 'customer' AND member_type = 'member' AND strftime('%Y-%m', last_shopping_at) = ?
        """, (current_month,))
        active_rows = cursor.fetchall()
        reports['active_members'] = []
        for r in active_rows:
            m = dict(r)
            cursor.execute("""
                SELECT COUNT(*) FROM orders 
                WHERE user_id = ? AND strftime('%Y-%m', created_at) = ? AND status != 'Dibatalkan'
            """, (m['id'], current_month))
            m['month_orders_count'] = cursor.fetchone()[0]
            reports['active_members'].append(m)
            
        reports['active_members_count'] = len(reports['active_members'])
        
        cursor.execute("SELECT SUM(amount) FROM member_registrations")
        row = cursor.fetchone()
        if row and row[0] is not None:
            reports['registration_revenue'] = float(row[0])
    except Exception as e:
        print("get_member_reports error:", e)
    finally:
        conn.close()
    return reports
