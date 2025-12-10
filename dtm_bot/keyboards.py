"""
Klaviaturalar - ReplyKeyboard va InlineKeyboard lar
"""

from aiogram.types import (
    ReplyKeyboardMarkup, 
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)


def get_main_menu() -> ReplyKeyboardMarkup:
    """Asosiy menyu klaviaturasi"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📝 Ro'yxatdan o'tish")],
            [KeyboardButton(text="📊 DTM natijalari"), KeyboardButton(text="📸 QR kod")],
            [KeyboardButton(text="✍️ Testga yozilish")],
            [KeyboardButton(text="ℹ️ Yordam")]
        ],
        resize_keyboard=True
    )
    return keyboard


def get_admin_menu() -> ReplyKeyboardMarkup:
    """Admin menyu klaviaturasi"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📝 Ro'yxatdan o'tish")],
            [KeyboardButton(text="📊 DTM natijalari"), KeyboardButton(text="📸 QR kod")],
            [KeyboardButton(text="✍️ Testga yozilish")],
            [KeyboardButton(text="⚙️ Admin panel")],
            [KeyboardButton(text="ℹ️ Yordam")]
        ],
        resize_keyboard=True
    )
    return keyboard


def get_phone_keyboard() -> ReplyKeyboardMarkup:
    """Telefon raqamini yuborish klaviaturasi"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📱 Telefon raqamni yuborish", request_contact=True)],
            [KeyboardButton(text="◀️ Orqaga")]
        ],
        resize_keyboard=True
    )
    return keyboard


def get_back_keyboard() -> ReplyKeyboardMarkup:
    """Orqaga tugmasi"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="◀️ Orqaga")]
        ],
        resize_keyboard=True
    )
    return keyboard


def get_subjects_keyboard() -> InlineKeyboardMarkup:
    """Fanlar ro'yxati - Inline keyboard"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔢 Matematika", callback_data="subject_matematika")],
            [InlineKeyboardButton(text="⚡ Fizika", callback_data="subject_fizika")],
            [InlineKeyboardButton(text="🇬🇧 Ingliz tili", callback_data="subject_ingliz")],
            [InlineKeyboardButton(text="⚗️ Kimyo", callback_data="subject_kimyo")]
        ]
    )
    return keyboard


def get_confirm_keyboard(subject: str) -> InlineKeyboardMarkup:
    """Tasdiqlash klaviaturasi"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"confirm_{subject}")],
            [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel")]
        ]
    )
    return keyboard