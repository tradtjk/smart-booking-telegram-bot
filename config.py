"""
Конфигурация бота.
Загрузка переменных окружения.
"""
import os
from typing import List

# Telegram Bot Token
TOKEN: str = os.getenv("TOKEN", "8470130050:AAHEbI75hYetYKfCELsUZd9TAmsd0Swhgjw")

# Список ID администраторов (через запятую в ENV)
# В демо-режиме: если ADMIN_IDS пусто, любой пользователь может быть админом
_admin_ids_str: str = os.getenv("ADMIN_IDS", "")
ADMIN_IDS: List[int] = [
    int(admin_id.strip()) 
    for admin_id in _admin_ids_str.split(",") 
    if admin_id.strip().isdigit()
]

# Демо-режим: разрешить всем доступ к админ-панели
DEMO_MODE: bool = len(ADMIN_IDS) == 0

# Available services
SERVICES = [
    "💇‍♂️ Consultation",
    "🛠 Technical Service",
    "📞 Online Meeting",
]

# Available time slots
TIME_SLOTS = [
    "10:00",
    "12:00",
    "14:00",
    "16:00",
]

# Message texts
MESSAGES = {
    "welcome": "Welcome 👋\nPlease select your role:",
    "select_service": "Select a service:",
    "select_date": "Select a date:",
    "select_time": "Select a time:",
    "enter_name": "Enter your name:",
    "enter_phone": "Enter your phone number:",
    "confirm_booking": "Please review your booking:\n\nService: {service}\nDate: {date}\nTime: {time}\nName: {name}\nPhone: {phone}",
    "booking_confirmed": "Thank you! Your booking has been sent to the administrator.",
    "booking_cancelled": "Booking cancelled.",
    "admin_panel": "Admin Panel",
    "admin_access_denied": "⛔ Access denied. You are not an administrator.",
    "no_bookings": "📭 No bookings found.",
    "stats_template": "📊 Statistics:\nTotal bookings: {total}\nNew: {new}\nConfirmed: {confirmed}\nCancelled: {cancelled}",
    "new_booking_notification": "📬 New Booking!\n\nID: {id}\nName: {name}\nService: {service}\nDate: {date}\nTime: {time}\nPhone: {phone}",
    "booking_status_updated": "Booking #{id} status updated: {status}",
    "invalid_input": "❌ Invalid input. Please try again.",
    "error_occurred": "❌ An error occurred. Please try again later.",
}

# Статусы записей
class BookingStatus:
    NEW = "NEW"
    CONFIRMED = "CONFIRMED"
    CANCELED = "CANCELED"
