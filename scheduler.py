from __future__ import annotations

import logging

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

from aiogram import Bot

from database import Database
from locales import t

log = logging.getLogger(__name__)


async def _check_reminders(bot: Bot, db: Database) -> None:
    due = await db.get_due_reminders()
    for r in due:
        try:
            booking = await db.get_booking_by_id(r["booking_id"])
            if booking and booking["status"] == "active":
                lang = await db.get_lang(r["user_id"])
                text = t(
                    lang,
                    "reminder_text",
                    service=t(lang, f"service_{booking['service']}"),
                    date=booking["date"],
                    time=booking["time_slot"],
                    booking_id=booking["booking_id"],
                )
                await bot.send_message(r["user_id"], text)
                log.info("Reminder sent for booking %s", r["booking_id"])
        except Exception as exc:
            log.warning("Failed to send reminder %s: %s", r["id"], exc)
        await db.mark_reminder_sent(r["id"])


def create_scheduler(bot: Bot, db: Database) -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler()
    scheduler.add_job(
        _check_reminders,
        trigger=IntervalTrigger(minutes=1),
        args=[bot, db],
        id="reminder_check",
        replace_existing=True,
    )
    return scheduler
