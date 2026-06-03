import random
import string
from datetime import datetime
from typing import Optional

import aiosqlite

DB_PATH = "bookings.db"

_SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    user_id          INTEGER PRIMARY KEY,
    language         TEXT    NOT NULL DEFAULT 'ru',
    phone            TEXT,
    reminder_minutes INTEGER,
    username         TEXT
);
CREATE TABLE IF NOT EXISTS bookings (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id  TEXT    UNIQUE NOT NULL,
    user_id     INTEGER NOT NULL,
    service     TEXT    NOT NULL,
    date        TEXT    NOT NULL,
    time_slot   TEXT    NOT NULL,
    status      TEXT    NOT NULL DEFAULT 'active',
    phone       TEXT,
    created_at  TEXT    NOT NULL
);
CREATE TABLE IF NOT EXISTS blocked_dates (
    date TEXT PRIMARY KEY
);
CREATE TABLE IF NOT EXISTS reminders (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id TEXT    NOT NULL,
    user_id    INTEGER NOT NULL,
    remind_at  TEXT    NOT NULL,
    sent       INTEGER NOT NULL DEFAULT 0
);
"""

_MIGRATIONS = [
    ("users",    "phone",            "TEXT"),
    ("users",    "reminder_minutes", "INTEGER"),
    ("users",    "username",         "TEXT"),
    ("bookings", "phone",            "TEXT"),
]


def _make_id() -> str:
    chars = string.ascii_uppercase + string.digits
    return "BK-" + "".join(random.choices(chars, k=6))


class Database:
    def __init__(self, path: str = DB_PATH):
        self.path = path

    async def init(self):
        async with aiosqlite.connect(self.path) as db:
            await db.executescript(_SCHEMA)
            for table, col, col_type in _MIGRATIONS:
                try:
                    await db.execute(f"ALTER TABLE {table} ADD COLUMN {col} {col_type}")
                except Exception:
                    pass
            await db.commit()

    # ── Language ──────────────────────────────────────────────────────────────

    async def get_lang(self, user_id: int) -> str:
        async with aiosqlite.connect(self.path) as db:
            async with db.execute(
                "SELECT language FROM users WHERE user_id = ?", (user_id,)
            ) as cur:
                row = await cur.fetchone()
        return row[0] if row else "ru"

    async def set_lang(self, user_id: int, lang: str):
        async with aiosqlite.connect(self.path) as db:
            await db.execute(
                "INSERT OR REPLACE INTO users (user_id, language) VALUES (?, ?)",
                (user_id, lang),
            )
            await db.commit()

    # ── User profile ──────────────────────────────────────────────────────────

    async def save_user(self, user_id: int, username: str, lang: str = "ru"):
        async with aiosqlite.connect(self.path) as db:
            await db.execute(
                "INSERT OR IGNORE INTO users (user_id, language, username) VALUES (?, ?, ?)",
                (user_id, lang, username),
            )
            await db.execute(
                "UPDATE users SET username=? WHERE user_id=?",
                (username, user_id),
            )
            await db.commit()

    async def get_user(self, user_id: int) -> Optional[dict]:
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT * FROM users WHERE user_id=?", (user_id,)
            ) as cur:
                row = await cur.fetchone()
        return dict(row) if row else None

    async def set_phone(self, user_id: int, phone: str):
        async with aiosqlite.connect(self.path) as db:
            await db.execute(
                "INSERT OR IGNORE INTO users (user_id, language) VALUES (?, 'ru')", (user_id,)
            )
            await db.execute(
                "UPDATE users SET phone=? WHERE user_id=?", (phone, user_id)
            )
            await db.commit()

    async def get_phone(self, user_id: int) -> Optional[str]:
        async with aiosqlite.connect(self.path) as db:
            async with db.execute(
                "SELECT phone FROM users WHERE user_id=?", (user_id,)
            ) as cur:
                row = await cur.fetchone()
        return row[0] if row else None

    async def set_reminder_minutes(self, user_id: int, minutes: Optional[int]):
        async with aiosqlite.connect(self.path) as db:
            await db.execute(
                "INSERT OR IGNORE INTO users (user_id, language) VALUES (?, 'ru')", (user_id,)
            )
            await db.execute(
                "UPDATE users SET reminder_minutes=? WHERE user_id=?", (minutes, user_id)
            )
            await db.commit()

    async def get_reminder_minutes(self, user_id: int) -> Optional[int]:
        async with aiosqlite.connect(self.path) as db:
            async with db.execute(
                "SELECT reminder_minutes FROM users WHERE user_id=?", (user_id,)
            ) as cur:
                row = await cur.fetchone()
        return row[0] if row else None

    # ── Bookings ──────────────────────────────────────────────────────────────

    async def is_slot_taken(self, service: str, date: str, time_slot: str) -> bool:
        async with aiosqlite.connect(self.path) as db:
            async with db.execute(
                "SELECT 1 FROM bookings"
                " WHERE service=? AND date=? AND time_slot=? AND status='active'",
                (service, date, time_slot),
            ) as cur:
                return await cur.fetchone() is not None

    async def create_booking(
        self,
        user_id: int,
        service: str,
        date: str,
        time_slot: str,
        phone: Optional[str] = None,
    ) -> Optional[str]:
        for _ in range(10):
            bid = _make_id()
            try:
                async with aiosqlite.connect(self.path) as db:
                    await db.execute(
                        "INSERT INTO bookings"
                        " (booking_id, user_id, service, date, time_slot, phone, created_at)"
                        " VALUES (?, ?, ?, ?, ?, ?, ?)",
                        (bid, user_id, service, date, time_slot, phone, datetime.now().isoformat()),
                    )
                    await db.commit()
                return bid
            except aiosqlite.IntegrityError:
                continue
        return None

    async def get_bookings(self, user_id: int) -> list[dict]:
        async with aiosqlite.connect(self.path) as db:
            async with db.execute(
                "SELECT booking_id, service, date, time_slot, phone"
                " FROM bookings WHERE user_id=? AND status='active'"
                " ORDER BY date, time_slot",
                (user_id,),
            ) as cur:
                rows = await cur.fetchall()
        return [
            {"booking_id": r[0], "service": r[1], "date": r[2], "time_slot": r[3], "phone": r[4]}
            for r in rows
        ]

    async def get_booking_by_id(self, booking_id: str) -> Optional[dict]:
        async with aiosqlite.connect(self.path) as db:
            async with db.execute(
                "SELECT booking_id, user_id, service, date, time_slot, phone, status"
                " FROM bookings WHERE booking_id=?",
                (booking_id,),
            ) as cur:
                row = await cur.fetchone()
        if not row:
            return None
        return {
            "booking_id": row[0], "user_id": row[1], "service": row[2],
            "date": row[3], "time_slot": row[4], "phone": row[5], "status": row[6],
        }

    async def cancel(self, booking_id: str, user_id: int) -> bool:
        async with aiosqlite.connect(self.path) as db:
            cur = await db.execute(
                "UPDATE bookings SET status='cancelled'"
                " WHERE booking_id=? AND user_id=? AND status='active'",
                (booking_id, user_id),
            )
            await db.commit()
        return cur.rowcount > 0

    async def admin_cancel(self, booking_id: str) -> bool:
        async with aiosqlite.connect(self.path) as db:
            cur = await db.execute(
                "UPDATE bookings SET status='cancelled' WHERE booking_id=? AND status='active'",
                (booking_id,),
            )
            await db.commit()
        return cur.rowcount > 0

    async def get_upcoming_bookings(self, limit: int = 30) -> list[dict]:
        today = datetime.now().strftime("%Y-%m-%d")
        async with aiosqlite.connect(self.path) as db:
            async with db.execute(
                "SELECT b.booking_id, b.user_id, b.service, b.date, b.time_slot,"
                " b.phone, u.username"
                " FROM bookings b LEFT JOIN users u ON b.user_id = u.user_id"
                " WHERE b.status='active' AND b.date >= ?"
                " ORDER BY b.date, b.time_slot LIMIT ?",
                (today, limit),
            ) as cur:
                rows = await cur.fetchall()
        return [
            {
                "booking_id": r[0], "user_id": r[1], "service": r[2],
                "date": r[3], "time_slot": r[4], "phone": r[5], "username": r[6],
            }
            for r in rows
        ]

    async def get_stats(self) -> dict:
        today = datetime.now().strftime("%Y-%m-%d")
        async with aiosqlite.connect(self.path) as db:
            async with db.execute(
                "SELECT COUNT(*) FROM bookings WHERE status='active'"
            ) as cur:
                total = (await cur.fetchone())[0]
            async with db.execute(
                "SELECT COUNT(*) FROM bookings WHERE status='active' AND date=?", (today,)
            ) as cur:
                today_count = (await cur.fetchone())[0]
            async with db.execute(
                "SELECT COUNT(DISTINCT user_id) FROM users"
            ) as cur:
                users = (await cur.fetchone())[0]
            async with db.execute(
                "SELECT COUNT(*) FROM bookings WHERE status='cancelled'"
            ) as cur:
                cancelled = (await cur.fetchone())[0]
        return {
            "total_active": total,
            "today": today_count,
            "users": users,
            "cancelled": cancelled,
        }

    # ── Blocked dates ─────────────────────────────────────────────────────────

    async def get_blocked_dates(self) -> set:
        async with aiosqlite.connect(self.path) as db:
            async with db.execute("SELECT date FROM blocked_dates") as cur:
                rows = await cur.fetchall()
        return {r[0] for r in rows}

    async def toggle_date_block(self, date: str) -> bool:
        """Returns True if date is now blocked, False if unblocked."""
        async with aiosqlite.connect(self.path) as db:
            async with db.execute(
                "SELECT 1 FROM blocked_dates WHERE date=?", (date,)
            ) as cur:
                exists = await cur.fetchone() is not None
            if exists:
                await db.execute("DELETE FROM blocked_dates WHERE date=?", (date,))
                await db.commit()
                return False
            else:
                await db.execute("INSERT INTO blocked_dates (date) VALUES (?)", (date,))
                await db.commit()
                return True

    # ── Reminders ─────────────────────────────────────────────────────────────

    async def add_reminder(self, booking_id: str, user_id: int, remind_at: str):
        async with aiosqlite.connect(self.path) as db:
            await db.execute(
                "DELETE FROM reminders WHERE booking_id=? AND sent=0", (booking_id,)
            )
            await db.execute(
                "INSERT INTO reminders (booking_id, user_id, remind_at, sent)"
                " VALUES (?, ?, ?, 0)",
                (booking_id, user_id, remind_at),
            )
            await db.commit()

    async def get_due_reminders(self) -> list[dict]:
        now = datetime.now().isoformat()
        async with aiosqlite.connect(self.path) as db:
            async with db.execute(
                "SELECT id, booking_id, user_id FROM reminders"
                " WHERE sent=0 AND remind_at <= ?",
                (now,),
            ) as cur:
                rows = await cur.fetchall()
        return [{"id": r[0], "booking_id": r[1], "user_id": r[2]} for r in rows]

    async def mark_reminder_sent(self, reminder_id: int):
        async with aiosqlite.connect(self.path) as db:
            await db.execute("UPDATE reminders SET sent=1 WHERE id=?", (reminder_id,))
            await db.commit()

    async def get_user_reminders(self, user_id: int) -> list[dict]:
        async with aiosqlite.connect(self.path) as db:
            async with db.execute(
                "SELECT r.id, r.booking_id, r.remind_at, b.service, b.date, b.time_slot"
                " FROM reminders r"
                " JOIN bookings b ON r.booking_id = b.booking_id"
                " WHERE r.user_id=? AND r.sent=0 AND b.status='active'"
                " ORDER BY r.remind_at",
                (user_id,),
            ) as cur:
                rows = await cur.fetchall()
        return [
            {
                "id": r[0], "booking_id": r[1], "remind_at": r[2],
                "service": r[3], "date": r[4], "time_slot": r[5],
            }
            for r in rows
        ]
