"""
Telegram Booking Bot
Основной файл бота.
"""
import logging
import io
from telegram import Update, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    filters,
)

from config import TOKEN, ADMIN_IDS, MESSAGES, BookingStatus, DEMO_MODE
from states import BookingStates, AdminStates, SELECT_ROLE
from keyboards import (
    get_main_menu_keyboard,
    get_role_keyboard,
    get_services_keyboard,
    get_dates_keyboard,
    get_times_keyboard,
    get_confirm_keyboard,
    get_admin_menu_keyboard,
    get_booking_actions_keyboard,
    get_back_to_admin_keyboard,
    get_cancel_keyboard,
)
import db

# Настройка логирования
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)


# ==================== COMMON COMMANDS ====================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handle /start command."""
    # Clear user data
    context.user_data.clear()
    
    await update.message.reply_text(
        MESSAGES["welcome"],
        reply_markup=get_main_menu_keyboard()
    )
    return SELECT_ROLE


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Cancel current action."""
    query = update.callback_query
    if query:
        await query.answer()
        await query.edit_message_text(
            MESSAGES["booking_cancelled"] + "\n\nPress /start to restart."
        )
    else:
        await update.message.reply_text(
            MESSAGES["booking_cancelled"] + "\n\nPress /start to restart."
        )
    
    context.user_data.clear()
    return ConversationHandler.END


# ==================== ROLE SELECTION ====================

async def role_selection_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handle role selection via text buttons."""
    text = update.message.text
    
    if text == "🧑 I'm a Client":
        await update.message.reply_text(
            MESSAGES["select_service"],
            reply_markup=get_services_keyboard()
        )
        return BookingStates.SELECT_SERVICE
    
    elif text == "👨‍💼 Admin (Demo)":
        user_id = update.message.from_user.id
        # Demo mode: anyone can be admin
        if DEMO_MODE or user_id in ADMIN_IDS:
            await update.message.reply_text(
                MESSAGES["admin_panel"],
                reply_markup=get_admin_menu_keyboard()
            )
            return AdminStates.MAIN_MENU
        else:
            await update.message.reply_text(
                MESSAGES["admin_access_denied"] + "\n\nPress /start to restart."
            )
            return ConversationHandler.END
    
    return SELECT_ROLE


async def role_selection(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handle role selection via inline buttons."""
    query = update.callback_query
    await query.answer()
    
    if query.data == "role_client":
        await query.edit_message_text(
            MESSAGES["select_service"],
            reply_markup=get_services_keyboard()
        )
        return BookingStates.SELECT_SERVICE
    
    elif query.data == "role_admin":
        user_id = query.from_user.id
        # Demo mode: anyone can be admin
        if DEMO_MODE or user_id in ADMIN_IDS:
            await query.edit_message_text(
                MESSAGES["admin_panel"],
                reply_markup=get_admin_menu_keyboard()
            )
            return AdminStates.MAIN_MENU
        else:
            await query.edit_message_text(
                MESSAGES["admin_access_denied"] + "\n\nPress /start to restart."
            )
            return ConversationHandler.END
    
    return ConversationHandler.END


# ==================== БРОНИРОВАНИЕ (КЛИЕНТ) ====================

async def select_service(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Выбор услуги."""
    query = update.callback_query
    await query.answer()
    
    if query.data == "cancel":
        return await cancel(update, context)
    
    service = query.data.replace("service_", "")
    context.user_data["service"] = service
    
    await query.edit_message_text(
        MESSAGES["select_date"],
        reply_markup=get_dates_keyboard()
    )
    return BookingStates.SELECT_DATE


async def select_date(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Выбор даты."""
    query = update.callback_query
    await query.answer()
    
    if query.data == "cancel":
        return await cancel(update, context)
    
    date = query.data.replace("date_", "")
    context.user_data["date"] = date
    
    await query.edit_message_text(
        MESSAGES["select_time"],
        reply_markup=get_times_keyboard()
    )
    return BookingStates.SELECT_TIME


async def select_time(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Выбор времени."""
    query = update.callback_query
    await query.answer()
    
    if query.data == "cancel":
        return await cancel(update, context)
    
    time = query.data.replace("time_", "")
    context.user_data["time"] = time
    
    await query.edit_message_text(
        MESSAGES["enter_name"],
        reply_markup=get_cancel_keyboard()
    )
    return BookingStates.ENTER_NAME


async def enter_name(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Ввод имени."""
    # Проверка на callback (кнопка отмены)
    if update.callback_query:
        query = update.callback_query
        await query.answer()
        if query.data == "cancel":
            return await cancel(update, context)
        return BookingStates.ENTER_NAME
    
    name = update.message.text.strip()
    
    if not name or len(name) < 2:
        await update.message.reply_text(
            MESSAGES["invalid_input"] + "\n" + MESSAGES["enter_name"],
            reply_markup=get_cancel_keyboard()
        )
        return BookingStates.ENTER_NAME
    
    context.user_data["name"] = name
    
    await update.message.reply_text(
        MESSAGES["enter_phone"],
        reply_markup=get_cancel_keyboard()
    )
    return BookingStates.ENTER_PHONE


async def enter_phone(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Ввод телефона."""
    # Проверка на callback (кнопка отмены)
    if update.callback_query:
        query = update.callback_query
        await query.answer()
        if query.data == "cancel":
            return await cancel(update, context)
        return BookingStates.ENTER_PHONE
    
    phone = update.message.text.strip()
    
    if not phone or len(phone) < 5:
        await update.message.reply_text(
            MESSAGES["invalid_input"] + "\n" + MESSAGES["enter_phone"],
            reply_markup=get_cancel_keyboard()
        )
        return BookingStates.ENTER_PHONE
    
    context.user_data["phone"] = phone
    
    # Формируем сообщение для подтверждения
    confirm_message = MESSAGES["confirm_booking"].format(
        service=context.user_data["service"],
        date=context.user_data["date"],
        time=context.user_data["time"],
        name=context.user_data["name"],
        phone=context.user_data["phone"]
    )
    
    await update.message.reply_text(
        confirm_message,
        reply_markup=get_confirm_keyboard()
    )
    return BookingStates.CONFIRM


async def confirm_booking(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Подтверждение записи."""
    query = update.callback_query
    await query.answer()
    
    if query.data == "confirm_no":
        return await cancel(update, context)
    
    if query.data == "confirm_yes":
        user_id = query.from_user.id
        
        # Сохраняем запись в БД
        booking_id = db.create_booking(
            user_id=user_id,
            name=context.user_data["name"],
            phone=context.user_data["phone"],
            service=context.user_data["service"],
            date=context.user_data["date"],
            time=context.user_data["time"]
        )
        
        # Уведомляем пользователя
        await query.edit_message_text(MESSAGES["booking_confirmed"])
        
        # Уведомляем администраторов
        notification = MESSAGES["new_booking_notification"].format(
            id=booking_id,
            name=context.user_data["name"],
            service=context.user_data["service"],
            date=context.user_data["date"],
            time=context.user_data["time"],
            phone=context.user_data["phone"]
        )
        
        for admin_id in ADMIN_IDS:
            try:
                await context.bot.send_message(
                    chat_id=admin_id,
                    text=notification,
                    reply_markup=get_booking_actions_keyboard(booking_id)
                )
            except Exception as e:
                logger.error(f"Не удалось отправить уведомление админу {admin_id}: {e}")
        
        context.user_data.clear()
        return ConversationHandler.END
    
    return BookingStates.CONFIRM


# ==================== АДМИН-ПАНЕЛЬ ====================

async def admin_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Показать меню администратора."""
    query = update.callback_query
    await query.answer()
    
    await query.edit_message_text(
        MESSAGES["admin_panel"],
        reply_markup=get_admin_menu_keyboard()
    )
    return AdminStates.MAIN_MENU


async def admin_all_bookings(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Показать все записи."""
    query = update.callback_query
    await query.answer()
    
    bookings = db.get_all_bookings()
    
    if not bookings:
        await query.edit_message_text(
            MESSAGES["no_bookings"],
            reply_markup=get_back_to_admin_keyboard()
        )
        return AdminStates.VIEW_BOOKINGS
    
    # Show each booking as a separate message
    await query.edit_message_text("📋 All Bookings:")
    
    for booking in bookings:
        status_emoji = {
            BookingStatus.NEW: "🆕",
            BookingStatus.CONFIRMED: "✅",
            BookingStatus.CANCELED: "❌"
        }.get(booking["status"], "❓")
        
        text = (
            f"ID: {booking['id']}\n"
            f"Name: {booking['name']}\n"
            f"Service: {booking['service']}\n"
            f"Date: {booking['date']}\n"
            f"Time: {booking['time']}\n"
            f"Phone: {booking['phone']}\n"
            f"Status: {status_emoji} {booking['status']}"
        )
        
        await query.message.reply_text(
            text,
            reply_markup=get_booking_actions_keyboard(booking["id"])
        )
    
    await query.message.reply_text(
        "👆 Select an action for the booking or return to menu",
        reply_markup=get_back_to_admin_keyboard()
    )
    
    return AdminStates.VIEW_BOOKINGS


async def admin_new_bookings(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Show only new bookings."""
    query = update.callback_query
    await query.answer()
    
    bookings = db.get_new_bookings()
    
    if not bookings:
        await query.edit_message_text(
            "📭 No new bookings.",
            reply_markup=get_back_to_admin_keyboard()
        )
        return AdminStates.VIEW_NEW_BOOKINGS
    
    await query.edit_message_text("⏳ New Bookings:")
    
    for booking in bookings:
        text = (
            f"ID: {booking['id']}\n"
            f"Name: {booking['name']}\n"
            f"Service: {booking['service']}\n"
            f"Date: {booking['date']}\n"
            f"Time: {booking['time']}\n"
            f"Phone: {booking['phone']}\n"
            f"Status: 🆕 {booking['status']}"
        )
        
        await query.message.reply_text(
            text,
            reply_markup=get_booking_actions_keyboard(booking["id"])
        )
    
    await query.message.reply_text(
        "👆 Select an action for the booking or return to menu",
        reply_markup=get_back_to_admin_keyboard()
    )
    
    return AdminStates.VIEW_NEW_BOOKINGS


async def admin_stats(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Показать статистику."""
    query = update.callback_query
    await query.answer()
    
    stats = db.get_statistics()
    
    text = MESSAGES["stats_template"].format(
        total=stats["total"],
        new=stats["new"],
        confirmed=stats["confirmed"],
        cancelled=stats["cancelled"]
    )
    
    await query.edit_message_text(
        text,
        reply_markup=get_back_to_admin_keyboard()
    )
    
    return AdminStates.MAIN_MENU


async def admin_export(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Export bookings to CSV."""
    query = update.callback_query
    await query.answer()
    
    csv_data = db.export_bookings_to_csv()
    
    # Convert StringIO to BytesIO for sending
    csv_bytes = io.BytesIO(csv_data.getvalue().encode('utf-8'))
    csv_bytes.name = "bookings_export.csv"
    
    await query.message.reply_document(
        document=csv_bytes,
        filename="bookings_export.csv",
        caption="📤 All bookings export"
    )
    
    await query.edit_message_text(
        "📤 CSV file sent!",
        reply_markup=get_back_to_admin_keyboard()
    )
    
    return AdminStates.MAIN_MENU


async def admin_back(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Возврат из админ-панели к выбору роли."""
    query = update.callback_query
    await query.answer()
    
    await query.edit_message_text(
        MESSAGES["welcome"],
        reply_markup=get_role_keyboard()
    )
    
    return ConversationHandler.END


async def booking_action(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handle booking actions (confirm/cancel)."""
    query = update.callback_query
    await query.answer()
    
    data = query.data
    
    if data.startswith("booking_confirm_"):
        booking_id = int(data.replace("booking_confirm_", ""))
        db.update_booking_status(booking_id, BookingStatus.CONFIRMED)
        status_text = "CONFIRMED ✅"
    elif data.startswith("booking_cancel_"):
        booking_id = int(data.replace("booking_cancel_", ""))
        db.update_booking_status(booking_id, BookingStatus.CANCELED)
        status_text = "CANCELLED ❌"
    else:
        return AdminStates.VIEW_BOOKINGS
    
    await query.edit_message_text(
        MESSAGES["booking_status_updated"].format(id=booking_id, status=status_text),
        reply_markup=get_back_to_admin_keyboard()
    )
    
    # Notify the client about status
    booking = db.get_booking_by_id(booking_id)
    if booking:
        try:
            await context.bot.send_message(
                chat_id=booking["user_id"],
                text=f"📬 Your booking #{booking_id} status updated: {status_text}"
            )
        except Exception as e:
            logger.error(f"Failed to send notification to client: {e}")
    
    return AdminStates.VIEW_BOOKINGS


# ==================== ОБРАБОТКА ОШИБОК ====================

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик ошибок."""
    logger.error(f"Ошибка: {context.error}")
    
    if update and update.effective_message:
        await update.effective_message.reply_text(MESSAGES["error_occurred"])


# ==================== MAIN ====================

def main() -> None:
    """Запуск бота."""
    # Инициализация БД
    db.init_db()
    
    # Проверка токена
    if not TOKEN:
        logger.error("TOKEN не установлен! Установите переменную окружения TOKEN.")
        return
    
    # Создание приложения
    application = Application.builder().token(TOKEN).build()
    
    # ConversationHandler for the entire bot
    conv_handler = ConversationHandler(
        entry_points=[
            CommandHandler("start", start),
            MessageHandler(filters.Regex("^(🧑 I'm a Client|👨‍💼 Admin \\(Demo\\))$"), role_selection_text),
        ],
        states={
            # Role selection
            SELECT_ROLE: [
                MessageHandler(filters.Regex("^(🧑 I'm a Client|👨‍💼 Admin \\(Demo\\))$"), role_selection_text),
            ],
            # Booking
            BookingStates.SELECT_SERVICE: [
                CallbackQueryHandler(select_service),
                MessageHandler(filters.Regex("^(🧑 I'm a Client|👨‍💼 Admin \\(Demo\\))$"), role_selection_text),
            ],
            BookingStates.SELECT_DATE: [
                CallbackQueryHandler(select_date),
                MessageHandler(filters.Regex("^(🧑 I'm a Client|👨‍💼 Admin \\(Demo\\))$"), role_selection_text),
            ],
            BookingStates.SELECT_TIME: [
                CallbackQueryHandler(select_time),
                MessageHandler(filters.Regex("^(🧑 I'm a Client|👨‍💼 Admin \\(Demo\\))$"), role_selection_text),
            ],
            BookingStates.ENTER_NAME: [
                MessageHandler(filters.Regex("^(🧑 I'm a Client|👨‍💼 Admin \\(Demo\\))$"), role_selection_text),
                MessageHandler(filters.TEXT & ~filters.COMMAND, enter_name),
                CallbackQueryHandler(enter_name),
            ],
            BookingStates.ENTER_PHONE: [
                MessageHandler(filters.Regex("^(🧑 I'm a Client|👨‍💼 Admin \\(Demo\\))$"), role_selection_text),
                MessageHandler(filters.TEXT & ~filters.COMMAND, enter_phone),
                CallbackQueryHandler(enter_phone),
            ],
            BookingStates.CONFIRM: [
                CallbackQueryHandler(confirm_booking),
                MessageHandler(filters.Regex("^(🧑 I'm a Client|👨‍💼 Admin \\(Demo\\))$"), role_selection_text),
            ],
            
            # Admin panel
            AdminStates.MAIN_MENU: [
                CallbackQueryHandler(admin_all_bookings, pattern="^admin_all_bookings$"),
                CallbackQueryHandler(admin_new_bookings, pattern="^admin_new_bookings$"),
                CallbackQueryHandler(admin_stats, pattern="^admin_stats$"),
                CallbackQueryHandler(admin_export, pattern="^admin_export$"),
                CallbackQueryHandler(admin_back, pattern="^admin_back$"),
                MessageHandler(filters.Regex("^(🧑 I'm a Client|👨‍💼 Admin \\(Demo\\))$"), role_selection_text),
            ],
            AdminStates.VIEW_BOOKINGS: [
                CallbackQueryHandler(booking_action, pattern="^booking_"),
                CallbackQueryHandler(admin_menu, pattern="^admin_menu$"),
                MessageHandler(filters.Regex("^(🧑 I'm a Client|👨‍💼 Admin \\(Demo\\))$"), role_selection_text),
            ],
            AdminStates.VIEW_NEW_BOOKINGS: [
                CallbackQueryHandler(booking_action, pattern="^booking_"),
                CallbackQueryHandler(admin_menu, pattern="^admin_menu$"),
                MessageHandler(filters.Regex("^(🧑 I'm a Client|👨‍💼 Admin \\(Demo\\))$"), role_selection_text),
            ],
        },
        fallbacks=[
            CommandHandler("start", start),
            CallbackQueryHandler(cancel, pattern="^cancel$"),
        ],
        allow_reentry=True,
    )
    
    # Добавляем основной handler
    application.add_handler(conv_handler)
    
    # Добавляем handler для действий с записями (для уведомлений админам)
    application.add_handler(CallbackQueryHandler(booking_action, pattern="^booking_"))
    application.add_handler(CallbackQueryHandler(admin_menu, pattern="^admin_menu$"))
    
    # Обработчик ошибок
    application.add_error_handler(error_handler)
    
    # Запуск бота
    logger.info("Бот запущен!")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
