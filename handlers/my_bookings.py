from __future__ import annotations

from aiogram import Router
from aiogram.types import CallbackQuery

from config import ADMIN_ID
from database import Database
from keyboards import CancelBkCB, cancel_bookings_kb, main_menu_kb
from locales import t
from utils import edit_or_send

router = Router()


async def render_bookings(callback: CallbackQuery, lang: str, db: Database) -> None:
    bookings = await db.get_bookings(callback.from_user.id)

    if not bookings:
        await edit_or_send(
            callback,
            t(lang, "no_bookings"),
            cancel_bookings_kb(lang, []),
            image="banner_mybookings",
        )
        return

    lines = [t(lang, "my_bookings_header")]
    for bk in bookings:
        lines.append(
            t(
                lang,
                "booking_item",
                booking_id=bk["booking_id"],
                service=t(lang, f"service_{bk['service']}"),
                date=bk["date"],
                time=bk["time_slot"],
            )
        )
    lines.append(t(lang, "cancel_hint"))

    await edit_or_send(
        callback,
        "".join(lines),
        cancel_bookings_kb(lang, bookings),
        image="banner_mybookings",
    )


@router.callback_query(CancelBkCB.filter())
async def handle_cancel(
    callback: CallbackQuery,
    callback_data: CancelBkCB,
    db: Database,
) -> None:
    lang = await db.get_lang(callback.from_user.id)

    if callback_data.booking_id == "_back":
        is_admin = ADMIN_ID != 0 and callback.from_user.id == ADMIN_ID
        await edit_or_send(
            callback,
            t(lang, "main_menu"),
            main_menu_kb(lang, is_admin=is_admin),
            image="banner_menu",
        )
        await callback.answer()
        return

    success = await db.cancel(callback_data.booking_id, callback.from_user.id)
    if success:
        await callback.answer(
            t(lang, "booking_cancelled", booking_id=callback_data.booking_id),
            show_alert=True,
        )
    await render_bookings(callback, lang, db)
