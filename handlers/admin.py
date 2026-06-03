from __future__ import annotations

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from config import ADMIN_ID
from database import Database
from keyboards import AdminBkCB, AdminCB, AdminDateCB, admin_bookings_kb, admin_dates_kb, admin_menu_kb, main_menu_kb
from locales import t
from utils import edit_or_send

router = Router()


def _is_admin(user_id: int) -> bool:
    return ADMIN_ID != 0 and user_id == ADMIN_ID


@router.message(Command("admin"))
async def cmd_admin(message: Message, db: Database) -> None:
    if not _is_admin(message.from_user.id):
        return
    lang = await db.get_lang(message.from_user.id)
    await message.answer(t(lang, "admin_panel"), reply_markup=admin_menu_kb(lang))


@router.callback_query(AdminCB.filter())
async def admin_menu(
    callback: CallbackQuery,
    callback_data: AdminCB,
    db: Database,
) -> None:
    if not _is_admin(callback.from_user.id):
        await callback.answer()
        return

    lang = await db.get_lang(callback.from_user.id)
    action = callback_data.action

    if action == "back":
        await edit_or_send(
            callback,
            t(lang, "main_menu"),
            main_menu_kb(lang, is_admin=True),
            image="banner_menu",
        )

    elif action == "stats":
        stats = await db.get_stats()
        text = t(lang, "admin_stats", **stats)
        await edit_or_send(callback, text, admin_menu_kb(lang), image="banner_admin")

    elif action == "dates":
        blocked = await db.get_blocked_dates()
        await edit_or_send(
            callback,
            t(lang, "admin_dates_header"),
            admin_dates_kb(lang, blocked),
            image="banner_admin",
        )

    elif action == "bookings":
        bookings = await db.get_upcoming_bookings()
        if not bookings:
            text = t(lang, "admin_no_bookings")
        else:
            lines = [t(lang, "admin_bookings_header")]
            for bk in bookings:
                user_str = (
                    f"@{bk['username']}" if bk.get("username") else str(bk["user_id"])
                )
                lines.append(
                    t(
                        lang,
                        "admin_booking_item",
                        booking_id=bk["booking_id"],
                        user=user_str,
                        service=t(lang, f"service_{bk['service']}"),
                        date=bk["date"],
                        time=bk["time_slot"],
                        phone=bk["phone"] or t(lang, "phone_none"),
                    )
                )
            text = "".join(lines)
        await edit_or_send(
            callback, text, admin_bookings_kb(lang, bookings), image="banner_admin"
        )

    await callback.answer()


@router.callback_query(AdminDateCB.filter())
async def admin_toggle_date(
    callback: CallbackQuery,
    callback_data: AdminDateCB,
    db: Database,
) -> None:
    if not _is_admin(callback.from_user.id):
        await callback.answer()
        return

    lang = await db.get_lang(callback.from_user.id)

    if callback_data.value == "_back":
        await edit_or_send(
            callback,
            t(lang, "admin_panel"),
            admin_menu_kb(lang),
            image="banner_admin",
        )
        await callback.answer()
        return

    now_blocked = await db.toggle_date_block(callback_data.value)
    msg_key = "date_blocked_msg" if now_blocked else "date_unblocked_msg"
    await callback.answer(t(lang, msg_key, date=callback_data.value), show_alert=True)

    # Refresh calendar
    blocked = await db.get_blocked_dates()
    await edit_or_send(
        callback,
        t(lang, "admin_dates_header"),
        admin_dates_kb(lang, blocked),
        image="banner_admin",
    )


@router.callback_query(AdminBkCB.filter())
async def admin_cancel_booking(
    callback: CallbackQuery,
    callback_data: AdminBkCB,
    db: Database,
) -> None:
    if not _is_admin(callback.from_user.id):
        await callback.answer()
        return

    lang = await db.get_lang(callback.from_user.id)

    if callback_data.booking_id == "_back":
        await edit_or_send(
            callback,
            t(lang, "admin_panel"),
            admin_menu_kb(lang),
            image="banner_admin",
        )
        await callback.answer()
        return

    await db.admin_cancel(callback_data.booking_id)
    await callback.answer(
        t(lang, "admin_cancel_confirm", booking_id=callback_data.booking_id),
        show_alert=True,
    )

    bookings = await db.get_upcoming_bookings()
    if not bookings:
        text = t(lang, "admin_no_bookings")
    else:
        lines = [t(lang, "admin_bookings_header")]
        for bk in bookings:
            user_str = f"@{bk['username']}" if bk.get("username") else str(bk["user_id"])
            lines.append(
                t(
                    lang,
                    "admin_booking_item",
                    booking_id=bk["booking_id"],
                    user=user_str,
                    service=t(lang, f"service_{bk['service']}"),
                    date=bk["date"],
                    time=bk["time_slot"],
                    phone=bk["phone"] or t(lang, "phone_none"),
                )
            )
        text = "".join(lines)
    await edit_or_send(
        callback, text, admin_bookings_kb(lang, bookings), image="banner_admin"
    )
