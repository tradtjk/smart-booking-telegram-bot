"""
Работа с базой данных SQLite.
CRUD операции для записей (bookings).
"""
import sqlite3
import csv
import io
from datetime import datetime
from typing import List, Optional, Dict, Any
from config import BookingStatus

DATABASE_NAME = "bookings.db"


def get_connection() -> sqlite3.Connection:
    """Получить подключение к базе данных."""
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Инициализация базы данных. Создание таблиц."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            service TEXT NOT NULL,
            date TEXT NOT NULL,
            time TEXT NOT NULL,
            status TEXT DEFAULT 'NEW',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.commit()
    conn.close()


def create_booking(
    user_id: int,
    name: str,
    phone: str,
    service: str,
    date: str,
    time: str
) -> int:
    """
    Создать новую запись.
    Возвращает ID созданной записи.
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO bookings (user_id, name, phone, service, date, time, status)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (user_id, name, phone, service, date, time, BookingStatus.NEW))
    
    booking_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return booking_id


def get_booking_by_id(booking_id: int) -> Optional[Dict[str, Any]]:
    """Получить запись по ID."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM bookings WHERE id = ?", (booking_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return dict(row)
    return None


def get_all_bookings() -> List[Dict[str, Any]]:
    """Получить все записи."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM bookings ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]


def get_new_bookings() -> List[Dict[str, Any]]:
    """Получить только новые записи (статус NEW)."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute(
        "SELECT * FROM bookings WHERE status = ? ORDER BY created_at DESC",
        (BookingStatus.NEW,)
    )
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]


def update_booking_status(booking_id: int, status: str) -> bool:
    """
    Обновить статус записи.
    Возвращает True если обновление успешно.
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute(
        "UPDATE bookings SET status = ? WHERE id = ?",
        (status, booking_id)
    )
    
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    
    return affected > 0


def get_statistics() -> Dict[str, int]:
    """Получить статистику по записям."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Общее количество
    cursor.execute("SELECT COUNT(*) FROM bookings")
    total = cursor.fetchone()[0]
    
    # Новые
    cursor.execute("SELECT COUNT(*) FROM bookings WHERE status = ?", (BookingStatus.NEW,))
    new = cursor.fetchone()[0]
    
    # Подтвержденные
    cursor.execute("SELECT COUNT(*) FROM bookings WHERE status = ?", (BookingStatus.CONFIRMED,))
    confirmed = cursor.fetchone()[0]
    
    # Отмененные
    cursor.execute("SELECT COUNT(*) FROM bookings WHERE status = ?", (BookingStatus.CANCELED,))
    cancelled = cursor.fetchone()[0]
    
    conn.close()
    
    return {
        "total": total,
        "new": new,
        "confirmed": confirmed,
        "cancelled": cancelled
    }


def export_bookings_to_csv() -> io.StringIO:
    """
    Экспортировать все записи в CSV.
    Возвращает StringIO объект с CSV данными.
    """
    bookings = get_all_bookings()
    
    output = io.StringIO()
    
    if bookings:
        fieldnames = ["id", "user_id", "name", "phone", "service", "date", "time", "status", "created_at"]
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        
        writer.writeheader()
        for booking in bookings:
            writer.writerow(booking)
    
    output.seek(0)
    return output


def delete_booking(booking_id: int) -> bool:
    """Удалить запись по ID."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM bookings WHERE id = ?", (booking_id,))
    
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    
    return affected > 0
