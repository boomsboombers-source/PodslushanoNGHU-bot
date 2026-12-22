# services/text.py
"""Утилиты для работы с текстом и клавиатурами."""

import re
import html
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def esc(s) -> str:
    """Экранирует пользовательский текст для parse_mode=HTML."""
    return html.escape(s or "", quote=False)


def strip_command_prefix(text: str, command: str) -> str:
    """
    Убирает префикс команды из текста/подписи, регистронезависимо.
    Пример: strip_command_prefix("!ЛС @user привет", "!лс") -> "@user привет"
    """
    if not text:
        return ""
    pattern = rf"^{re.escape(command)}\s*"
    return re.sub(pattern, "", text, count=1, flags=re.IGNORECASE).strip()


def strip_command_and_target(text: str, command: str, target: str) -> str:
    """
    Убирает префикс команды и target (ID или @username) из текста.
    Пример: strip_command_and_target("!лс @user привет", "!лс", "@user") -> "привет"
    """
    if not text:
        return ""
    # Сначала убираем команду
    cleaned = strip_command_prefix(text, command)
    # Потом target в начале
    if target and cleaned.startswith(target):
        cleaned = cleaned[len(target):].lstrip()
    return cleaned


def get_user_mode(user_id: int, admin_ids: list = None, moderator_ids: list = None) -> str:
    """Определяет режим пользователя: 'admin', 'moder' или 'default'."""
    if admin_ids is None:
        from config import ADMIN_IDS, MODERATOR_IDS
        admin_ids = ADMIN_IDS
        moderator_ids = MODERATOR_IDS
    if user_id in admin_ids:
        return "admin"
    if user_id in moderator_ids:
        return "moder"
    return "default"


def get_main_keyboard(user_id: int = None, mode: str = "default") -> ReplyKeyboardMarkup:
    """Создаёт основную клавиатуру бота."""
    from config import ADMIN_IDS, MODERATOR_IDS, STAFF_IDS
    rows = [
        [KeyboardButton(text="📅 События"), KeyboardButton(text="📋 Команды")],
        [KeyboardButton(text="📌 Замены"), KeyboardButton(text="📅 Репетиции")],
    ]
    if mode == "admin" and user_id in ADMIN_IDS:
        rows.insert(0, [KeyboardButton(text="🛡 Модер-панель"), KeyboardButton(text="🛠 Админ-панель")])
    elif mode == "moder" and user_id in STAFF_IDS:
        rows.insert(0, [KeyboardButton(text="🛡 Модер-панель")])
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True, is_persistent=True, input_field_placeholder="Напиши сообщение для канала...")