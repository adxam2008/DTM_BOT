"""
Admin panel - To'liq boshqaruv paneli
"""

from database import Database
import os

db = Database()


def clear_screen():
    """Ekranni tozalash"""
    os.system('cls' if os.name == 'nt' else 'clear')


def add_result():
    """Natija qo'shish"""
    clear_screen()
    print("\n" + "="*60)
    print("📊 DTM NATIJASINI QO'SHISH")
    print("="*60)
    
    dtm_id = input("\n🆔 DTM ID kiriting (masalan: DTM901234567): ").strip()
    
    # Agar DTM prefiksi yo'q bo'lsa, qo'shish
    if dtm_id and not dtm_id.upper().startswith('DTM'):
        dtm_id = f"DTM{dtm_id}"
        print(f"ℹ️  ID to'ldirildi: {dtm_id}")
    
    # ID mavjudligini tekshirish
    result = db.get_dtm_result(dtm_id)
    
    if not result:
        print(f"\n❌ {dtm_id} topilmadi!")
        print("Ro'yxatdan o'tgan foydalanuvchilarni ko'rish uchun menyudan 2 ni tanlang.")
        input("\nDavom etish uchun Enter bosing...")
        return
    
    print(f"\n✅ Topildi: {result['full_name']}")
    
    if result.get('has_result'):
        print(f"\n⚠️  Bu foydalanuvchi uchun natija allaqachon mavjud!")
        print(f"Ball: {result['score']}, Fan: {result['subject']}")
        overwrite = input("\nYangi natija kiritmoqchimisiz? (ha/yo'q): ").lower()
        if overwrite not in ['ha', 'yes', 'y', 'xa']:
            return
    
    # Ballni kiritish
    while True:
        score_input = input("\n⭐ Ball kiriting (0-200): ").strip()
        try:
            score = int(score_input)
            if 0 <= score <= 200:
                break
            else:
                print("❌ Ball 0 dan 200 gacha bo'lishi kerak!")
        except ValueError:
            print("❌ Faqat raqam kiriting!")
    
    # Fanni tanlash
    print("\n" + "="*60)
    print("📚 Fanni tanlang:")
    print("="*60)
    print("1. 🔢 Matematika")
    print("2. ⚡ Fizika")
    print("3. 🇬🇧 Ingliz tili")
    print("4. ⚗️  Kimyo")
    print("5. 🧬 Biologiya")
    print("6. 🌍 Geografiya")
    print("7. 📚 Adabiyot")
    print("8. 📜 Tarix")
    print("9. ✏️  Boshqa")
    print("="*60)
    
    subjects = {
        "1": "Matematika",
        "2": "Fizika",
        "3": "Ingliz tili",
        "4": "Kimyo",
        "5": "Biologiya",
        "6": "Geografiya",
        "7": "Adabiyot",
        "8": "Tarix",
        "9": None
    }
    
    subject_choice = input("\nRaqamni kiriting (1-9): ").strip()
    
    if subject_choice == "9":
        subject = input("Fan nomini kiriting: ").strip()
    else:
        subject = subjects.get(subject_choice, "Matematika")
    
    # Tasdiqlash
    print("\n" + "="*60)
    print("📋 TASDIQLASH")
    print("="*60)
    print(f"🆔 DTM ID: {dtm_id}")
    print(f"👤 F.I.O: {result['full_name']}")
    print(f"⭐ Ball: {score}")
    print(f"📚 Fan: {subject}")
    print("="*60)
    
    confirm = input("\nTasdiqlaysizmi? (ha/yo'q): ").lower()
    
    if confirm in ['ha', 'yes', 'y', 'xa']:
        try:
            db.add_sample_result(dtm_id, result['full_name'], score, subject)
            print("\n✅ Natija muvaffaqiyatli qo'shildi!")
            print(f"📊 {result['full_name']} - {score} ball ({subject})")
        except Exception as e:
            print(f"\n❌ Xatolik: {e}")
    else:
        print("\n❌ Bekor qilindi")
    
    input("\nDavom etish uchun Enter bosing...")


def list_users():
    """Barcha foydalanuvchilarni ko'rsatish"""
    clear_screen()
    print("\n" + "="*70)
    print("👥 RO'YXATDAN O'TGAN FOYDALANUVCHILAR")
    print("="*70)
    
    conn = db.get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT u.dtm_id, 
               u.last_name || ' ' || u.first_name || ' ' || u.middle_name as full_name,
               u.phone,
               CASE WHEN r.score IS NULL THEN 'Hali yo\'q' 
                    ELSE CAST(r.score AS TEXT) || ' (' || r.subject || ')' 
               END as result
        FROM users u
        LEFT JOIN dtm_results r ON u.dtm_id = r.dtm_id
        ORDER BY u.created_at DESC
    """)
    
    rows = cursor.fetchall()
    conn.close()
    
    if not rows:
        print("\n❌ Hech kim ro'yxatdan o'tmagan!")
        input("\nDavom etish uchun Enter bosing...")
        return
    
    print(f"\n📊 Jami: {len(rows)} ta foydalanuvchi\n")
    print(f"{'№':<4} {'DTM ID':<15} {'F.I.O':<30} {'Natija':<20}")
    print("-" * 70)
    
    for i, row in enumerate(rows, 1):
        print(f"{i:<4} {row[0]:<15} {row[1]:<30} {row[3]:<20}")
    
    print("=" * 70)
    input("\nDavom etish uchun Enter bosing...")


def search_user():
    """Foydalanuvchini qidirish"""
    clear_screen()
    print("\n" + "="*60)
    print("🔍 FOYDALANUVCHINI QIDIRISH")
    print("="*60)
    
    search = input("\nIsm, familiya yoki DTM ID kiriting: ").strip()
    
    conn = db.get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT u.dtm_id, 
               u.last_name || ' ' || u.first_name || ' ' || u.middle_name as full_name,
               u.phone,
               r.score,
               r.subject,
               r.test_date
        FROM users u
        LEFT JOIN dtm_results r ON u.dtm_id = r.dtm_id
        WHERE u.dtm_id LIKE ? 
           OR u.first_name LIKE ?
           OR u.last_name LIKE ?
           OR u.middle_name LIKE ?
    """, (f'%{search}%', f'%{search}%', f'%{search}%', f'%{search}%'))
    
    rows = cursor.fetchall()
    conn.close()
    
    if not rows:
        print(f"\n❌ '{search}' bo'yicha hech narsa topilmadi!")
        input("\nDavom etish uchun Enter bosing...")
        return
    
    print(f"\n✅ {len(rows)} ta natija topildi:\n")
    
    for row in rows:
        print("=" * 60)
        print(f"🆔 DTM ID: {row[0]}")
        print(f"👤 F.I.O: {row[1]}")
        print(f"📱 Telefon: {row[2]}")
        
        if row[3]:
            print(f"⭐ Ball: {row[3]}")
            print(f"📚 Fan: {row[4]}")
            print(f"📅 Sana: {row[5]}")
        else:
            print("📊 Natija: Hali e'lon qilinmagan")
    
    print("=" * 60)
    input("\nDavom etish uchun Enter bosing...")


def statistics():
    """Statistika ko'rsatish"""
    clear_screen()
    print("\n" + "="*60)
    print("📈 STATISTIKA")
    print("="*60)
    
    conn = db.get_connection()
    cursor = conn.cursor()
    
    # Jami foydalanuvchilar
    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]
    
    # Natija berilganlar
    cursor.execute("SELECT COUNT(*) FROM dtm_results")
    total_results = cursor.fetchone()[0]
    
    # O'rtacha ball
    cursor.execute("SELECT AVG(score) FROM dtm_results")
    avg_score = cursor.fetchone()[0]
    avg_score = round(avg_score, 2) if avg_score else 0
    
    # Eng yuqori ball
    cursor.execute("SELECT MAX(score) FROM dtm_results")
    max_score = cursor.fetchone()[0] or 0
    
    # Fanlar bo'yicha
    cursor.execute("""
        SELECT subject, COUNT(*) as count, AVG(score) as avg
        FROM dtm_results
        GROUP BY subject
        ORDER BY count DESC
    """)
    subjects_stat = cursor.fetchall()
    
    conn.close()
    
    print(f"\n👥 Jami ro'yxatdan o'tganlar: {total_users}")
    print(f"📊 Natija berilganlar: {total_results}")
    print(f"⏳ Kutayotganlar: {total_users - total_results}")
    print(f"\n⭐ O'rtacha ball: {avg_score}")
    print(f"🏆 Eng yuqori ball: {max_score}")
    
    if subjects_stat:
        print("\n" + "="*60)
        print("📚 FANLAR BO'YICHA:")
        print("="*60)
        for subject, count, avg in subjects_stat:
            print(f"{subject:<20} - {count} ta talaba (o'rtacha: {round(avg, 2)})")
    
    print("=" * 60)
    input("\nDavom etish uchun Enter bosing...")


def delete_result():
    """Natijani o'chirish"""
    clear_screen()
    print("\n" + "="*60)
    print("🗑️  NATIJANI O'CHIRISH")
    print("="*60)
    
    dtm_id = input("\n🆔 DTM ID kiriting: ").strip()
    
    result = db.get_dtm_result(dtm_id)
    
    if not result:
        print(f"\n❌ {dtm_id} topilmadi!")
        input("\nDavom etish uchun Enter bosing...")
        return
    
    if not result.get('has_result'):
        print(f"\n❌ Bu foydalanuvchi uchun natija yo'q!")
        input("\nDavom etish uchun Enter bosing...")
        return
    
    print(f"\n📋 Topildi:")
    print(f"👤 F.I.O: {result['full_name']}")
    print(f"⭐ Ball: {result['score']}")
    print(f"📚 Fan: {result['subject']}")
    
    confirm = input("\n⚠️  Natijani o'chirmoqchimisiz? (ha/yo'q): ").lower()
    
    if confirm in ['ha', 'yes', 'y', 'xa']:
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM dtm_results WHERE dtm_id = ?", (dtm_id,))
        conn.commit()
        conn.close()
        print("\n✅ Natija o'chirildi!")
    else:
        print("\n❌ Bekor qilindi")
    
    input("\nDavom etish uchun Enter bosing...")


def main():
    """Asosiy menyu"""
    while True:
        clear_screen()
        print("\n" + "="*60)
        print("⚙️  ADMIN PANEL - DTM BOT")
        print("="*60)
        print("1. 📊 Natija qo'shish / tahrirlash")
        print("2. 👥 Foydalanuvchilar ro'yxati")
        print("3. 🔍 Foydalanuvchini qidirish")
        print("4. 📈 Statistika")
        print("5. 🗑️  Natijani o'chirish")
        print("6. 🚪 Chiqish")
        print("="*60)
        
        choice = input("\nTanlang (1-6): ").strip()
        
        if choice == "1":
            add_result()
        elif choice == "2":
            list_users()
        elif choice == "3":
            search_user()
        elif choice == "4":
            statistics()
        elif choice == "5":
            delete_result()
        elif choice == "6":
            clear_screen()
            print("\n👋 Xayr!")
            break
        else:
            print("\n❌ Noto'g'ri tanlov!")
            input("\nDavom etish uchun Enter bosing...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Dastur to'xtatildi")