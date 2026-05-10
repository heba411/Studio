"""
database.py — Mohsen Studio
إدارة قاعدة البيانات SQLite
"""

import sqlite3
import hashlib
import secrets
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mohsen_studio.db")


def get_connection() -> sqlite3.Connection:
    """إنشاء اتصال بقاعدة البيانات"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # نقدر نوصل للداتا باسم العمود
    conn.execute("PRAGMA journal_mode=WAL")  # أداء أفضل
    return conn


# ─── التشفير ────────────────────────────────────────────────────────────────

def hash_password(password: str, salt: str = None) -> tuple:
    """
    تشفير الباسورد بـ SHA-256 + Salt
    Returns: (hashed_password, salt)
    """
    if salt is None:
        salt = secrets.token_hex(32)
    hashed = hashlib.sha256((password + salt).encode("utf-8")).hexdigest()
    return hashed, salt


def verify_password(password: str, hashed: str, salt: str) -> bool:
    """التحقق من صحة الباسورد"""
    return hash_password(password, salt)[0] == hashed


# ─── تهيئة قاعدة البيانات ────────────────────────────────────────────────────

def initialize_database():
    """
    إنشاء الجداول وإضافة الأدمن الافتراضي في أول تشغيل
    """
    conn = get_connection()
    cursor = conn.cursor()

    # ── جدول المستخدمين ──
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            username      TEXT    UNIQUE NOT NULL,
            password_hash TEXT    NOT NULL,
            salt          TEXT    NOT NULL,
            role          TEXT    NOT NULL CHECK(role IN ('admin', 'cashier')),
            full_name     TEXT    DEFAULT '',
            is_active     INTEGER DEFAULT 1,
            created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_login    TIMESTAMP
        )
    """)

    # ── ئ الأدمن الافتراضي لو مفيش يوزرز ──
    count = cursor.execute("SELECT COUNT(*) FROM users").fetchone()[0]

    if count == 0:
        hashed, salt = hash_password("admin123")
        cursor.execute("""
            INSERT INTO users (username, password_hash, salt, role, full_name)
            VALUES (?, ?, ?, 'admin', 'المدير العام')
        """, ("admin", hashed, salt))

        print("=" * 50)
        print("✅ تم إنشاء حساب الأدمن الافتراضي")
        print("   اسم المستخدم : admin")
        print("   كلمة المرور  : admin123")
        print("   ⚠️  يُنصح بتغيير الباسورد فور الدخول")
        print("=" * 50)

    conn.commit()
    conn.close()


# ─── عمليات المستخدمين ───────────────────────────────────────────────────────

def verify_login(username: str, password: str) -> dict | None:
    """
    التحقق من بيانات الدخول
    Returns: dict بيانات اليوزر لو صح، None لو غلط
    """
    conn = get_connection()
    cursor = conn.cursor()

    user = cursor.execute(
        "SELECT * FROM users WHERE username = ? AND is_active = 1",
        (username.strip(),)
    ).fetchone()

    if user is None:
        conn.close()
        return None

    if verify_password(password, user["password_hash"], user["salt"]):
        # تحديث آخر تسجيل دخول
        cursor.execute(
            "UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?",
            (user["id"],)
        )
        conn.commit()
        conn.close()
        return dict(user)

    conn.close()
    return None


def get_all_users() -> list:
    """جلب كل المستخدمين (للأدمن)"""
    conn = get_connection()
    users = conn.execute(
        "SELECT id, username, full_name, role, is_active, created_at, last_login FROM users ORDER BY id"
    ).fetchall()
    conn.close()
    return [dict(u) for u in users]


def add_user(username: str, password: str, role: str, full_name: str = "") -> bool:
    """إضافة مستخدم جديد — Returns True لو نجح"""
    try:
        conn = get_connection()
        hashed, salt = hash_password(password)
        conn.execute(
            "INSERT INTO users (username, password_hash, salt, role, full_name) VALUES (?, ?, ?, ?, ?)",
            (username.strip(), hashed, salt, role, full_name.strip())
        )
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False  # اسم المستخدم موجود بالفعل


def update_user(user_id: int, full_name: str, role: str, is_active: int) -> bool:
    """تعديل بيانات مستخدم"""
    try:
        conn = get_connection()
        conn.execute(
            "UPDATE users SET full_name=?, role=?, is_active=? WHERE id=?",
            (full_name, role, is_active, user_id)
        )
        conn.commit()
        conn.close()
        return True
    except Exception:
        return False


def change_password(user_id: int, new_password: str) -> bool:
    """تغيير باسورد مستخدم"""
    try:
        conn = get_connection()
        hashed, salt = hash_password(new_password)
        conn.execute(
            "UPDATE users SET password_hash=?, salt=? WHERE id=?",
            (hashed, salt, user_id)
        )
        conn.commit()
        conn.close()
        return True
    except Exception:
        return False


def delete_user(user_id: int) -> bool:
    """حذف مستخدم (مينفعش تحذف نفسك)"""
    try:
        conn = get_connection()
        conn.execute("DELETE FROM users WHERE id=?", (user_id,))
        conn.commit()
        conn.close()
        return True
    except Exception:
        return False
