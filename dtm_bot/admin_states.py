"""
Admin state-lari
"""

from aiogram.fsm.state import State, StatesGroup


class AdminAddResultStates(StatesGroup):
    """Admin natija qo'shish uchun state-lar"""
    waiting_for_dtm_id = State()
    waiting_for_score = State()
    waiting_for_subject = State()


class AdminAddAdminStates(StatesGroup):
    """Yangi admin qo'shish uchun state-lar"""
    waiting_for_user_id = State()
    waiting_for_confirm = State()


class AdminDeleteStates(StatesGroup):
    """O'chirish uchun state-lar"""
    waiting_for_dtm_id = State()
    waiting_for_confirm = State()