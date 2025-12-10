"""
Ma'lumotlar modellari - User va Test uchun klasslar
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class User:
    """Foydalanuvchi ma'lumotlari"""
    user_id: int
    phone: str
    first_name: str
    last_name: str
    middle_name: str
    dtm_id: Optional[str] = None
    
    
@dataclass
class TestRegistration:
    """Test ro'yxatdan o'tish ma'lumotlari"""
    user_id: int
    subject: str
    username: Optional[str] = None