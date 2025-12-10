"""
State lar - Foydalanuvchi holatlari
"""

from aiogram.fsm.state import State, StatesGroup


class RegistrationStates(StatesGroup):
    """Ro'yxatdan o'tish uchun state-lar"""
    waiting_for_phone = State()
    waiting_for_first_name = State()
    waiting_for_last_name = State()
    waiting_for_middle_name = State()


class DTMResultStates(StatesGroup):
    """DTM natijalari uchun state"""
    waiting_for_dtm_id = State()