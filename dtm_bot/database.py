"""
Ma'lumotlar bazasi bilan ishlash - SQLite
"""

import sqlite3
from typing import Optional, List
from models import User, TestRegistration
from config import DATABASE_NAME


class Database:
    def __init__(self, db_name: str = DATABASE_NAME):
        """Ma'lumotlar bazasini boshlash"""
        self.db_name = db_name
        self.create_tables()
    
    def get_connection(self):
        """Ma'lumotlar bazasiga ulanish"""
        return sqlite3.connect(self.db_name)
    
    def create_tables(self):
        """Jadvallarni yaratish"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Users jadvali
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                phone TEXT NOT NULL,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                middle_name TEXT NOT NULL,
                dtm_id TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Test registrations jadvali
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS test_registrations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                username TEXT,
                subject TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        """)
        
        # DTM results jadvali (namuna uchun)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS dtm_results (
                dtm_id TEXT PRIMARY KEY,
                full_name TEXT NOT NULL,
                score INTEGER NOT NULL,
                subject TEXT NOT NULL,
                test_date DATE
            )
        """)
        
        conn.commit()
        conn.close()
    
    def add_user(self, user: User) -> str:
        """Yangi foydalanuvchi qo'shish va noyob DTM ID berish"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Avval user_id bo'yicha tekshirish (qayta ro'yxatdan o'tishni oldini olish)
            cursor.execute("SELECT dtm_id FROM users WHERE user_id = ?", (user.user_id,))
            existing = cursor.fetchone()
            
            if existing:
                conn.close()
                return existing[0]  # Eski ID ni qaytarish
            
            # Noyob DTM ID yaratish
            import random
            import time
            
            # User ID va vaqt asosida noyob ID
            timestamp = str(int(time.time()))[-6:]  # Oxirgi 6 raqam
            random_num = str(random.randint(100, 999))
            dtm_id = f"DTM{timestamp}{random_num}"
            
            # Agar bunday ID mavjud bo'lsa, yangisini yaratish
            while True:
                cursor.execute("SELECT dtm_id FROM users WHERE dtm_id = ?", (dtm_id,))
                if not cursor.fetchone():
                    break
                random_num = str(random.randint(100, 999))
                dtm_id = f"DTM{timestamp}{random_num}"
            
            cursor.execute("""
                INSERT INTO users 
                (user_id, phone, first_name, last_name, middle_name, dtm_id)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (user.user_id, user.phone, user.first_name, 
                  user.last_name, user.middle_name, dtm_id))
            
            conn.commit()
            conn.close()
            return dtm_id
        except Exception as e:
            print(f"Xatolik: {e}")
            return None
    
    def get_user(self, user_id: int) -> Optional[User]:
        """Foydalanuvchi ma'lumotlarini olish"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT user_id, phone, first_name, last_name, middle_name, dtm_id
            FROM users WHERE user_id = ?
        """, (user_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return User(*row)
        return None
    
    def get_user_by_dtm_id(self, dtm_id: str) -> Optional[User]:
        """DTM ID orqali foydalanuvchini topish"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT user_id, phone, first_name, last_name, middle_name, dtm_id
            FROM users WHERE dtm_id = ?
        """, (dtm_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return User(*row)
        return None
    
    def add_test_registration(self, test_reg: TestRegistration) -> bool:
        """Test ro'yxatdan o'tishni saqlash"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO test_registrations (user_id, username, subject)
                VALUES (?, ?, ?)
            """, (test_reg.user_id, test_reg.username, test_reg.subject))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Xatolik: {e}")
            return False
    
    def get_dtm_result(self, dtm_id: str) -> Optional[dict]:
        """DTM ID orqali natijani olish"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Avval users jadvalidan tekshirish
        cursor.execute("""
            SELECT u.dtm_id, 
                   u.last_name || ' ' || u.first_name || ' ' || u.middle_name as full_name,
                   r.score, r.subject, r.test_date
            FROM users u
            LEFT JOIN dtm_results r ON u.dtm_id = r.dtm_id
            WHERE u.dtm_id = ?
        """, (dtm_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            # Agar natija mavjud bo'lsa
            if row[2] is not None:
                return {
                    "dtm_id": row[0],
                    "full_name": row[1],
                    "score": row[2],
                    "subject": row[3],
                    "test_date": row[4],
                    "has_result": True
                }
            else:
                # Foydalanuvchi mavjud, lekin natija hali yo'q
                return {
                    "dtm_id": row[0],
                    "full_name": row[1],
                    "has_result": False
                }
        return None
    
    def add_sample_result(self, dtm_id: str, full_name: str, score: int, subject: str):
        """Namuna natija qo'shish (test uchun)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT OR REPLACE INTO dtm_results (dtm_id, full_name, score, subject, test_date)
            VALUES (?, ?, ?, ?, DATE('now'))
        """, (dtm_id, full_name, score, subject))
        
        conn.commit()
        conn.close()
    
    def get_user_by_dtm_id(self, dtm_id: str) -> Optional[User]:
        """DTM ID orqali foydalanuvchini topish"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT user_id, phone, first_name, last_name, middle_name, dtm_id
            FROM users WHERE dtm_id = ?
        """, (dtm_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return User(*row)
        return None