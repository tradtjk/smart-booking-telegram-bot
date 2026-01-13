"""
FSM состояния для бота.
Управление состояниями пользователя.
"""
from telegram.ext import ConversationHandler

# Состояние выбора роли
SELECT_ROLE = 100

# Состояния для процесса бронирования
class BookingStates:
    SELECT_SERVICE = 0
    SELECT_DATE = 1
    SELECT_TIME = 2
    ENTER_NAME = 3
    ENTER_PHONE = 4
    CONFIRM = 5

# Состояния для админ-панели
class AdminStates:
    MAIN_MENU = 10
    VIEW_BOOKINGS = 11
    VIEW_NEW_BOOKINGS = 12
    MANAGE_BOOKING = 13
