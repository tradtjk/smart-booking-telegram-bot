"""
Клавиатуры для бота.
Все InlineKeyboard и ReplyKeyboard кнопки.
"""
from datetime import datetime, timedelta
from typing import List
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton
from config import SERVICES, TIME_SLOTS


def get_main_menu_keyboard() -> ReplyKeyboardMarkup:
    """Main menu keyboard (bottom buttons)."""
    keyboard = [
        [KeyboardButton("🧑 I'm a Client"), KeyboardButton("👨‍💼 Admin (Demo)")],
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=False)


def get_role_keyboard() -> InlineKeyboardMarkup:
    """Role selection keyboard."""
    keyboard = [
        [InlineKeyboardButton("🧑 I'm a Client", callback_data="role_client")],
        [InlineKeyboardButton("👨‍💼 Admin (Demo)", callback_data="role_admin")],
    ]
    return InlineKeyboardMarkup(keyboard)


def get_services_keyboard() -> InlineKeyboardMarkup:
    """Service selection keyboard."""
    keyboard = []
    for service in SERVICES:
        keyboard.append([InlineKeyboardButton(service, callback_data=f"service_{service}")])
    keyboard.append([InlineKeyboardButton("❌ Cancel", callback_data="cancel")])
    return InlineKeyboardMarkup(keyboard)


def get_dates_keyboard() -> InlineKeyboardMarkup:
    """Date selection keyboard (today, tomorrow, day after tomorrow)."""
    today = datetime.now()
    dates = [
        ("Today", today.strftime("%d.%m.%Y")),
        ("Tomorrow", (today + timedelta(days=1)).strftime("%d.%m.%Y")),
        ("Day After Tomorrow", (today + timedelta(days=2)).strftime("%d.%m.%Y")),
    ]
    
    keyboard = []
    for label, date_str in dates:
        keyboard.append([InlineKeyboardButton(f"📅 {label} ({date_str})", callback_data=f"date_{date_str}")])
    keyboard.append([InlineKeyboardButton("❌ Cancel", callback_data="cancel")])
    return InlineKeyboardMarkup(keyboard)


def get_times_keyboard() -> InlineKeyboardMarkup:
    """Time selection keyboard."""
    keyboard = []
    for time_slot in TIME_SLOTS:
        keyboard.append([InlineKeyboardButton(f"🕐 {time_slot}", callback_data=f"time_{time_slot}")])
    keyboard.append([InlineKeyboardButton("❌ Cancel", callback_data="cancel")])
    return InlineKeyboardMarkup(keyboard)


def get_confirm_keyboard() -> InlineKeyboardMarkup:
    """Booking confirmation keyboard."""
    keyboard = [
        [InlineKeyboardButton("✅ Confirm", callback_data="confirm_yes")],
        [InlineKeyboardButton("❌ Cancel", callback_data="confirm_no")],
    ]
    return InlineKeyboardMarkup(keyboard)


def get_admin_menu_keyboard() -> InlineKeyboardMarkup:
    """Admin main menu."""
    keyboard = [
        [InlineKeyboardButton("📋 All Bookings", callback_data="admin_all_bookings")],
        [InlineKeyboardButton("⏳ New Bookings", callback_data="admin_new_bookings")],
        [InlineKeyboardButton("📊 Statistics", callback_data="admin_stats")],
        [InlineKeyboardButton("📤 Export CSV", callback_data="admin_export")],
        [InlineKeyboardButton("🔙 Back", callback_data="admin_back")],
    ]
    return InlineKeyboardMarkup(keyboard)


def get_booking_actions_keyboard(booking_id: int) -> InlineKeyboardMarkup:
    """Booking actions keyboard."""
    keyboard = [
        [
            InlineKeyboardButton("✅ Confirm", callback_data=f"booking_confirm_{booking_id}"),
            InlineKeyboardButton("❌ Cancel", callback_data=f"booking_cancel_{booking_id}"),
        ],
        [InlineKeyboardButton("🔙 Back", callback_data="admin_menu")],
    ]
    return InlineKeyboardMarkup(keyboard)


def get_back_to_admin_keyboard() -> InlineKeyboardMarkup:
    """Back to admin panel button."""
    keyboard = [
        [InlineKeyboardButton("🔙 Admin Menu", callback_data="admin_menu")],
    ]
    return InlineKeyboardMarkup(keyboard)


def get_cancel_keyboard() -> InlineKeyboardMarkup:
    """Cancel button."""
    keyboard = [
        [InlineKeyboardButton("❌ Cancel", callback_data="cancel")],
    ]
    return InlineKeyboardMarkup(keyboard)
