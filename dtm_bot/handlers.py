"""
Handlerlar - Barcha bot buyruqlari va xabarlarni qayta ishlash
"""

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from keyboards import (
    get_main_menu, 
    get_admin_menu,
    get_phone_keyboard, 
    get_back_keyboard,
    get_subjects_keyboard,
    get_confirm_keyboard
)
from states import RegistrationStates, DTMResultStates
from database import Database
from models import User, TestRegistration
from config import ADMIN_ID, ADMIN_IDS, CALL_CENTER, ADMIN_USERNAME
from qr_utils import generate_qr_code, read_qr_from_image
from aiogram.types import BufferedInputFile
from admin_states import AdminAddResultStates, AdminAddAdminStates, AdminDeleteStates

# Router yaratish
router = Router()
db = Database()


# Admin tekshirish funksiyasi
def is_admin(user_id: int) -> bool:
    """User admin ekanligini tekshirish"""
    return user_id in ADMIN_IDS


# ============= START VA ASOSIY MENYU =============

@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext):
    """Bot ishga tushganda"""
    await state.clear()  # Barcha state-larni tozalash
    
    # Admin yoki oddiy user ekanligini tekshirish
    if is_admin(message.from_user.id):
        keyboard = get_admin_menu()
        text = f"Assalomu alaykum, Admin!\n\n🎓 DTM ro'yxatdan o'tish botiga xush kelibsiz.\n\nQuyidagi menyudan kerakli bo'limni tanlang:"
    else:
        keyboard = get_main_menu()
        text = f"Assalomu alaykum, {message.from_user.first_name}!\n\n🎓 DTM ro'yxatdan o'tish botiga xush kelibsiz.\n\nQuyidagi menyudan kerakli bo'limni tanlang:"
    
    await message.answer(text, reply_markup=keyboard)


@router.message(F.text == "◀️ Orqaga")
async def back_to_menu(message: Message, state: FSMContext):
    """Asosiy menyuga qaytish"""
    await state.clear()
    
    # Admin yoki oddiy user
    if is_admin(message.from_user.id):
        keyboard = get_admin_menu()
    else:
        keyboard = get_main_menu()
    
    await message.answer("Asosiy menyu:", reply_markup=keyboard)


# ============= RO'YXATDAN O'TISH =============

@router.message(F.text == "📝 Ro'yxatdan o'tish")
async def registration_start(message: Message, state: FSMContext):
    """Ro'yxatdan o'tishni boshlash"""
    await state.set_state(RegistrationStates.waiting_for_phone)
    await message.answer(
        "📱 Iltimos, telefon raqamingizni yuboring:\n\n"
        "Pastdagi tugmani bosing yoki raqamni qo'lda kiriting.\n"
        "Format: +998901234567",
        reply_markup=get_phone_keyboard()
    )


@router.message(RegistrationStates.waiting_for_phone, F.contact)
async def process_contact(message: Message, state: FSMContext):
    """Telefon raqamni qabul qilish (tugma orqali)"""
    phone = message.contact.phone_number
    await state.update_data(phone=phone)
    await state.set_state(RegistrationStates.waiting_for_first_name)
    await message.answer(
        "✅ Telefon raqam qabul qilindi!\n\n"
        "Endi ismingizni kiriting:",
        reply_markup=get_back_keyboard()
    )


@router.message(RegistrationStates.waiting_for_phone, F.text)
async def process_phone_text(message: Message, state: FSMContext):
    """Telefon raqamni qabul qilish (matn orqali)"""
    if message.text == "◀️ Orqaga":
        await back_to_menu(message, state)
        return
    
    phone = message.text
    # Oddiy tekshirish
    if not phone.startswith("+998") or len(phone) < 13:
        await message.answer(
            "❌ Noto'g'ri format!\n\n"
            "Iltimos, telefon raqamni to'g'ri formatda kiriting:\n"
            "+998901234567"
        )
        return
    
    await state.update_data(phone=phone)
    await state.set_state(RegistrationStates.waiting_for_first_name)
    await message.answer(
        "✅ Telefon raqam qabul qilindi!\n\n"
        "Endi ismingizni kiriting:",
        reply_markup=get_back_keyboard()
    )


@router.message(RegistrationStates.waiting_for_first_name, F.text)
async def process_first_name(message: Message, state: FSMContext):
    """Ismni qabul qilish"""
    if message.text == "◀️ Orqaga":
        await back_to_menu(message, state)
        return
    
    await state.update_data(first_name=message.text)
    await state.set_state(RegistrationStates.waiting_for_last_name)
    await message.answer(
        "Familiyangizni kiriting:",
        reply_markup=get_back_keyboard()
    )


@router.message(RegistrationStates.waiting_for_last_name, F.text)
async def process_last_name(message: Message, state: FSMContext):
    """Familiyani qabul qilish"""
    if message.text == "◀️ Orqaga":
        await back_to_menu(message, state)
        return
    
    await state.update_data(last_name=message.text)
    await state.set_state(RegistrationStates.waiting_for_middle_name)
    await message.answer(
        "Otangizning ismini kiriting:",
        reply_markup=get_back_keyboard()
    )


@router.message(RegistrationStates.waiting_for_middle_name, F.text)
async def process_middle_name(message: Message, state: FSMContext, bot):
    """Otasining ismini qabul qilish va ma'lumotlarni saqlash"""
    if message.text == "◀️ Orqaga":
        await back_to_menu(message, state)
        return
    
    await state.update_data(middle_name=message.text)
    data = await state.get_data()
    
    # User obyektini yaratish
    user = User(
        user_id=message.from_user.id,
        phone=data['phone'],
        first_name=data['first_name'],
        last_name=data['last_name'],
        middle_name=data['middle_name']
    )
    
    # Ma'lumotlar bazasiga saqlash
    dtm_id = db.add_user(user)
    
    if dtm_id:
        # QR kod yaratish
        full_name = f"{data['last_name']} {data['first_name']} {data['middle_name']}"
        qr_image = generate_qr_code(dtm_id, full_name)
        
        # QR kodni yuborish
        photo = BufferedInputFile(qr_image.read(), filename=f"qr_{dtm_id}.png")
        await message.answer_photo(
            photo=photo,
            caption=(
                "✅ Ro'yxatdan o'tish muvaffaqiyatli yakunlandi!\n\n"
                f"📱 Telefon: {data['phone']}\n"
                f"👤 F.I.O: {full_name}\n\n"
                f"🆔 Sizning DTM ID raqamingiz:\n"
                f"<code>{dtm_id}</code>\n\n"
                "📸 Bu QR kodni saqlang!\n"
                "• Natijalarni tekshirish uchun QR kodni skan qiling\n"
                "• Yoki ID raqamni kiriting\n\n"
                "⚠️ QR kod va ID ni yodlab qoying!\n"
                "📊 Natijalar imtihon tugagandan keyin e'lon qilinadi."
            ),
            parse_mode="HTML",
            reply_markup=get_main_menu()
        )
        
        # Adminga xabar yuborish
        try:
            await bot.send_message(
                ADMIN_ID,
                f"📝 Yangi ro'yxatdan o'tish:\n\n"
                f"👤 F.I.O: {full_name}\n"
                f"📱 Telefon: {data['phone']}\n"
                f"🆔 DTM ID: {dtm_id}\n"
                f"🆔 User ID: {message.from_user.id}\n"
                f"👨‍💼 Username: @{message.from_user.username or 'Yo\'q'}"
            )
        except Exception as e:
            print(f"Adminga xabar yuborishda xatolik: {e}")
    else:
        await message.answer(
            "❌ Xatolik yuz berdi. Iltimos, qaytadan urinib ko'ring.",
            reply_markup=get_main_menu()
        )
    
    await state.clear()


# ============= DTM NATIJALARI =============

@router.message(F.text == "📊 DTM natijalari")
async def dtm_results_start(message: Message, state: FSMContext):
    """DTM natijalari bo'limi"""
    await state.set_state(DTMResultStates.waiting_for_dtm_id)
    await message.answer(
        "🔍 DTM ID raqamingizni kiriting:\n\n"
        "Masalan: DTM123456",
        reply_markup=get_back_keyboard()
    )


@router.message(DTMResultStates.waiting_for_dtm_id, F.text)
async def process_dtm_id(message: Message, state: FSMContext):
    """DTM ID ni qabul qilish va natijani ko'rsatish"""
    if message.text == "◀️ Orqaga":
        await back_to_menu(message, state)
        return
    
    dtm_id = message.text.strip()
    
    # Agar DTM prefiksi yo'q bo'lsa, qo'shish
    if dtm_id and not dtm_id.upper().startswith('DTM'):
        dtm_id = f"DTM{dtm_id}"
    
    # DEBUG - konsolga chiqarish
    print(f"🔍 DEBUG: Kiritilgan ID: '{dtm_id}'")
    print(f"🔍 DEBUG: ID uzunligi: {len(dtm_id)}")
    
    result = db.get_dtm_result(dtm_id)
    
    # DEBUG - natijani ko'rish
    print(f"🔍 DEBUG: Ma'lumotlar bazasidan: {result}")
    
    if result:
        if result.get('has_result'):
            # Natija mavjud
            await message.answer(
                f"📊 DTM Natijalaringiz:\n\n"
                f"🆔 ID: {result['dtm_id']}\n"
                f"👤 F.I.O: {result['full_name']}\n"
                f"📚 Fan: {result['subject']}\n"
                f"⭐ Ball: {result['score']}\n"
                f"📅 Sana: {result['test_date']}",
                reply_markup=get_main_menu()
            )
        else:
            # Foydalanuvchi mavjud, lekin natija hali yo'q
            await message.answer(
                f"📋 Ma'lumotlaringiz topildi:\n\n"
                f"🆔 ID: {result['dtm_id']}\n"
                f"👤 F.I.O: {result['full_name']}\n\n"
                f"⏳ Natijalaringiz hali e'lon qilinmagan.\n"
                f"🕐 Imtihon tugagandan keyin natijalar ko'rinadi.\n\n"
                f"Iltimos, keyinroq qayta tekshiring.",
                reply_markup=get_main_menu()
            )
        await state.clear()
    else:
        await message.answer(
            "❌ Bunday ID topilmadi!\n\n"
            "Iltimos, ID raqamni tekshirib qaytadan kiriting.",
            reply_markup=get_back_keyboard()
        )


# ============= TESTGA YOZILISH =============

@router.message(F.text == "✍️ Testga yozilish")
async def test_registration_start(message: Message):
    """Testga yozilish bo'limi"""
    await message.answer(
        "📚 Testga yozilish uchun fanni tanlang:",
        reply_markup=get_subjects_keyboard()
    )


@router.callback_query(F.data.startswith("subject_"))
async def process_subject_selection(callback: CallbackQuery):
    """Fan tanlanganida tasdiqlash"""
    subject = callback.data.replace("subject_", "")
    
    # Fan nomini to'liq ko'rinishga keltirish
    subject_names = {
        "matematika": "Matematika",
        "fizika": "Fizika",
        "ingliz": "Ingliz tili",
        "kimyo": "Kimyo"
    }
    
    subject_full = subject_names.get(subject, subject)
    
    await callback.message.edit_text(
        f"Siz tanladingiz: {subject_full}\n\n"
        "Tasdiqlaysizmi?",
        reply_markup=get_confirm_keyboard(subject)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("confirm_"))
async def process_confirmation(callback: CallbackQuery, bot):
    """Tanlovni tasdiqlash"""
    subject = callback.data.replace("confirm_", "")
    
    # Fan nomini to'liq ko'rinishga keltirish
    subject_names = {
        "matematika": "Matematika",
        "fizika": "Fizika",
        "ingliz": "Ingliz tili",
        "kimyo": "Kimyo"
    }
    
    subject_full = subject_names.get(subject, subject)
    
    # Ma'lumotlar bazasiga saqlash
    test_reg = TestRegistration(
        user_id=callback.from_user.id,
        subject=subject_full,
        username=callback.from_user.username
    )
    
    if db.add_test_registration(test_reg):
        await callback.message.edit_text(
            f"✅ Siz {subject_full} fanidan testga muvaffaqiyatli yozildingiz!\n\n"
            "Tez orada siz bilan bog'lanamiz."
        )
        
        # Adminga xabar yuborish
        try:
            user = db.get_user(callback.from_user.id)
            user_info = ""
            if user:
                user_info = f"\n👤 F.I.O: {user.last_name} {user.first_name} {user.middle_name}\n📱 Telefon: {user.phone}"
            
            await bot.send_message(
                ADMIN_ID,
                f"✍️ Yangi testga yozilish:\n\n"
                f"📚 Fan: {subject_full}\n"
                f"🆔 User ID: {callback.from_user.id}\n"
                f"👨‍💼 Username: @{callback.from_user.username or 'Yo\'q'}"
                f"{user_info}"
            )
        except Exception as e:
            print(f"Adminga xabar yuborishda xatolik: {e}")
    else:
        await callback.message.edit_text(
            "❌ Xatolik yuz berdi. Iltimos, qaytadan urinib ko'ring."
        )
    
    await callback.answer()


@router.callback_query(F.data == "cancel")
async def process_cancel(callback: CallbackQuery):
    """Bekor qilish"""
    await callback.message.edit_text(
        "❌ Bekor qilindi.\n\n"
        "Asosiy menyudan boshqa bo'limni tanlashingiz mumkin."
    )
    await callback.answer()


# ============= YORDAM =============

@router.message(F.text == "📸 QR kod")
async def show_qr_code(message: Message):
    """QR kodni qayta ko'rsatish"""
    user = db.get_user(message.from_user.id)
    
    if not user:
        await message.answer(
            "❌ Siz hali ro'yxatdan o'tmagansiz!\n\n"
            "Iltimos, avval ro'yxatdan o'ting.",
            reply_markup=get_main_menu()
        )
        return
    
    # QR kod yaratish
    full_name = f"{user.last_name} {user.first_name} {user.middle_name}"
    qr_image = generate_qr_code(user.dtm_id, full_name)
    
    # QR kodni yuborish
    photo = BufferedInputFile(qr_image.read(), filename=f"qr_{user.dtm_id}.png")
    await message.answer_photo(
        photo=photo,
        caption=(
            f"📸 Sizning QR kodingiz:\n\n"
            f"🆔 DTM ID: <code>{user.dtm_id}</code>\n"
            f"👤 F.I.O: {full_name}\n\n"
            "📊 Natijalarni tekshirish uchun:\n"
            "• QR kodni skan qiling\n"
            "• Yoki ID ni kiriting"
        ),
        parse_mode="HTML",
        reply_markup=get_main_menu()
    )


# ============= ADMIN QR KOD SKAN QILISH =============

@router.message(F.photo, F.from_user.id == ADMIN_ID)
async def admin_scan_qr(message: Message, state: FSMContext, bot):
    """Admin QR kod yuborsa - o'qish va natija kiritish"""
    
    await message.answer("🔍 QR kod o'qilmoqda...")
    
    # Eng katta rasmni olish
    photo = message.photo[-1]
    file = await bot.get_file(photo.file_id)
    
    # Rasmni yuklab olish
    photo_bytes = await bot.download_file(file.file_path)
    
    # QR kodni o'qish
    dtm_id = read_qr_from_image(photo_bytes.read())
    
    if not dtm_id:
        await message.answer(
            "❌ QR kod o'qilmadi yoki DTM ID topilmadi!\n\n"
            "Iltimos, aniq QR kod rasmini yuboring."
        )
        return
    
    # Foydalanuvchini topish
    result = db.get_dtm_result(dtm_id)
    
    if not result:
        await message.answer(
            f"❌ DTM ID: {dtm_id}\n\n"
            "Bu ID ma'lumotlar bazasida topilmadi!"
        )
        return
    
    # Ma'lumotlarni state ga saqlash
    await state.update_data(
        dtm_id=dtm_id,
        full_name=result['full_name']
    )
    
    # Mavjud natijani ko'rsatish
    if result.get('has_result'):
        status_text = (
            f"⚠️ Mavjud natija:\n"
            f"⭐ Ball: {result['score']}\n"
            f"📚 Fan: {result['subject']}\n\n"
        )
    else:
        status_text = "✅ Natija hali kiritilmagan.\n\n"
    
    await state.set_state(AdminAddResultStates.waiting_for_score)
    await message.answer(
        f"📊 QR kod o'qildi!\n\n"
        f"🆔 DTM ID: {dtm_id}\n"
        f"👤 F.I.O: {result['full_name']}\n\n"
        f"{status_text}"
        f"⭐ Ball kiriting (0-200):"
    )


@router.message(AdminAddResultStates.waiting_for_score)
async def admin_input_score(message: Message, state: FSMContext):
    """Admin ball kiritadi"""
    
    if not is_admin(message.from_user.id):
        return
    
    try:
        score = int(message.text)
        if not (0 <= score <= 200):
            await message.answer("❌ Ball 0 dan 200 gacha bo'lishi kerak!\n\nQaytadan kiriting:")
            return
    except ValueError:
        await message.answer("❌ Faqat raqam kiriting!\n\nQaytadan kiriting:")
        return
    
    # Ballni saqlash
    await state.update_data(score=score)
    await state.set_state(AdminAddResultStates.waiting_for_subject)
    
    await message.answer(
        f"✅ Ball: {score}\n\n"
        "📚 Fanni kiriting yoki tanlang:\n\n"
        "1️⃣ Matematika\n"
        "2️⃣ Fizika\n"
        "3️⃣ Ingliz tili\n"
        "4️⃣ Kimyo\n"
        "5️⃣ Biologiya\n"
        "6️⃣ Geografiya\n"
        "7️⃣ Adabiyot\n"
        "8️⃣ Tarix\n\n"
        "Raqam yoki fan nomini kiriting:"
    )


@router.message(AdminAddResultStates.waiting_for_subject, F.from_user.id.in_(ADMIN_IDS))
async def admin_input_subject(message: Message, state: FSMContext, bot):
    """Admin fan tanlaydi va saqlaydi"""
    
    subjects = {
        "1": "Matematika",
        "2": "Fizika",
        "3": "Ingliz tili",
        "4": "Kimyo",
        "5": "Biologiya",
        "6": "Geografiya",
        "7": "Adabiyot",
        "8": "Tarix"
    }
    
    subject = subjects.get(message.text, message.text)
    
    # Ma'lumotlarni olish
    data = await state.get_data()
    dtm_id = data['dtm_id']
    full_name = data['full_name']
    score = data['score']
    
    # Ma'lumotlar bazasiga saqlash
    try:
        db.add_sample_result(dtm_id, full_name, score, subject)
        
        await message.answer(
            f"✅ Natija saqlandi!\n\n"
            f"🆔 DTM ID: {dtm_id}\n"
            f"👤 F.I.O: {full_name}\n"
            f"⭐ Ball: {score}\n"
            f"📚 Fan: {subject}\n\n"
            f"📤 Foydalanuvchiga xabar yuborilmoqda..."
        )
        
        # Foydalanuvchini topish va xabar yuborish
        user = db.get_user_by_dtm_id(dtm_id)
        
        if user:
            try:
                await bot.send_message(
                    user.user_id,
                    f"🎉 DTM natijalaringiz e'lon qilindi!\n\n"
                    f"🆔 DTM ID: {dtm_id}\n"
                    f"👤 F.I.O: {full_name}\n"
                    f"📚 Fan: {subject}\n"
                    f"⭐ Ball: {score}\n\n"
                    f"📊 Tabriklaymiz! 🎊"
                )
                await message.answer("✅ Foydalanuvchiga xabar yuborildi!")
            except Exception as e:
                await message.answer(f"⚠️ Foydalanuvchiga xabar yuborishda xatolik: {e}")
        else:
            await message.answer("⚠️ Foydalanuvchi topilmadi, xabar yuborilmadi.")
        
    except Exception as e:
        await message.answer(f"❌ Xatolik: {e}")
    
    await state.clear()


@router.message(F.text == "ℹ️ Yordam")
async def help_section(message: Message):
    """Yordam bo'limi"""
    await message.answer(
        "ℹ️ Yordam bo'limi\n\n"
        "Savollaringiz bo'lsa quyidagilar bilan bog'laning:\n\n"
        f"📞 Call-center: {CALL_CENTER}\n"
        f"👨‍💼 Admin: {ADMIN_USERNAME}\n\n"
        "Bot haqida:\n"
        "• Ro'yxatdan o'tish uchun telefon raqamingizni yuboring\n"
        "• DTM natijalarini ID orqali tekshiring\n"
        "• Testga online yoziling\n\n"
        "Murojaat uchun rahmat! 🙏",
        reply_markup=get_main_menu()
    )