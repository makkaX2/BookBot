from __future__ import annotations

import re
from datetime import datetime, timedelta

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Contact, Message

from config import ADMIN_ID
from database import Database
from keyboards import (
    ConfirmCB,
    DateCB,
    SvcCB,
    TimeCB,
    confirm_kb,
    dates_kb,
    main_menu_kb,
    phone_request_kb,
    remove_kb,
    service_name,
    services_kb,
    times_kb,
)
from locales import reminder_label, t
from states import Booking
from utils import edit_or_send

router = Router()

_PHONE_RE = re.compile(r"^\+?[\d\s\-]{7,15}$")


def _clean_phone(raw: str) -> str:
    return re.sub(r"[\s\-]", "", raw)


async def _go_to_confirm(callback_or_msg, lang: str, state: FSMContext, db: Database) -> None:
    data = await state.get_data()
    phone = data.get("phone") or await db.get_phone(
        callback_or_msg.from_user.id
        if hasattr(callback_or_msg, "from_user")
        else callback_or_msg.from_user.id
    ) or t(lang, "phone_none")

    await state.set_state(Booking.confirm)
    text = t(
        lang,
        "booking_summary",
        service=service_name(lang, data["service"]),
        date=data["date"],
        time=data["time"],
        phone=phone,
    )
    if hasattr(callback_or_msg, "message"):
        await edit_or_send(callback_or_msg, text, confirm_kb(lang), image="banner_booking")
    else:
        await callback_or_msg.answer(text, reply_markup=confirm_kb(lang))


@router.callback_query(SvcCB.filter())
async def choose_service(
    callback: CallbackQuery,
    callback_data: SvcCB,
    db: Database,
    state: FSMContext,
) -> None:
    lang = await db.get_lang(callback.from_user.id)

    if callback_data.key == "_back":
        await state.clear()
        from config import ADMIN_ID as _AID
        is_admin = _AID != 0 and callback.from_user.id == _AID
        await edit_or_send(
            callback,
            t(lang, "main_menu"),
            main_menu_kb(lang, is_admin=is_admin),
            image="banner_menu",
        )
        await callback.answer()
        return

    await state.update_data(service=callback_data.key)
    await state.set_state(Booking.date)
    kb = await dates_kb(lang, db)
    await edit_or_send(callback, t(lang, "choose_date"), kb, image="banner_booking")
    await callback.answer()


@router.callback_query(DateCB.filter())
async def choose_date(
    callback: CallbackQuery,
    callback_data: DateCB,
    db: Database,
    state: FSMContext,
) -> None:
    lang = await db.get_lang(callback.from_user.id)

    if callback_data.value == "_back":
        await state.set_state(Booking.service)
        await edit_or_send(
            callback, t(lang, "choose_service"), services_kb(lang), image="banner_booking"
        )
        await callback.answer()
        return

    # Check if date became blocked between renders
    blocked = await db.get_blocked_dates()
    if callback_data.value in blocked:
        await callback.answer(t(lang, "date_unavailable"), show_alert=True)
        return

    await state.update_data(date=callback_data.value)
    await state.set_state(Booking.time)
    data = await state.get_data()
    kb = await times_kb(lang, data["service"], callback_data.value, db)
    await edit_or_send(callback, t(lang, "choose_time"), kb, image="banner_booking")
    await callback.answer()


@router.callback_query(TimeCB.filter())
async def choose_time(
    callback: CallbackQuery,
    callback_data: TimeCB,
    db: Database,
    state: FSMContext,
) -> None:
    lang = await db.get_lang(callback.from_user.id)

    if callback_data.value == "_back":
        await state.set_state(Booking.date)
        from keyboards import dates_kb
        kb = await dates_kb(lang, db)
        await edit_or_send(callback, t(lang, "choose_date"), kb, image="banner_booking")
        await callback.answer()
        return

    if callback_data.taken:
        await callback.answer(t(lang, "slot_taken"), show_alert=True)
        return

    await state.update_data(time=callback_data.value)

    # Check if user has a saved phone; if not, request it
    phone = await db.get_phone(callback.from_user.id)
    if not phone:
        await state.set_state(Booking.phone)
        await callback.message.answer(t(lang, "ask_phone"), reply_markup=phone_request_kb(lang))
        await callback.answer()
        return

    await callback.answer()
    await _go_to_confirm(callback, lang, state, db)


@router.message(Booking.phone, F.contact)
async def booking_receive_contact(
    message: Message, db: Database, state: FSMContext
) -> None:
    lang = await db.get_lang(message.from_user.id)
    contact: Contact = message.contact
    phone = _clean_phone(contact.phone_number)
    await db.set_phone(message.from_user.id, phone)
    await state.update_data(phone=phone)
    await message.answer(t(lang, "phone_saved"), reply_markup=remove_kb())
    await _show_confirm_after_phone(message, lang, state, db)


@router.message(Booking.phone, F.text)
async def booking_receive_phone_text(
    message: Message, db: Database, state: FSMContext
) -> None:
    lang = await db.get_lang(message.from_user.id)
    raw = message.text.strip()

    if raw.startswith("/"):
        return

    if not _PHONE_RE.match(raw):
        await message.answer(t(lang, "phone_invalid"))
        return

    phone = _clean_phone(raw)
    await db.set_phone(message.from_user.id, phone)
    await state.update_data(phone=phone)
    await message.answer(t(lang, "phone_saved"), reply_markup=remove_kb())
    await _show_confirm_after_phone(message, lang, state, db)


async def _show_confirm_after_phone(
    message: Message, lang: str, state: FSMContext, db: Database
) -> None:
    data = await state.get_data()
    phone = data.get("phone") or t(lang, "phone_none")
    await state.set_state(Booking.confirm)
    text = t(
        lang,
        "booking_summary",
        service=service_name(lang, data["service"]),
        date=data["date"],
        time=data["time"],
        phone=phone,
    )
    await message.answer(text, reply_markup=confirm_kb(lang))


@router.callback_query(ConfirmCB.filter())
async def confirm_booking(
    callback: CallbackQuery,
    callback_data: ConfirmCB,
    db: Database,
    state: FSMContext,
) -> None:
    lang = await db.get_lang(callback.from_user.id)
    data = await state.get_data()

    if callback_data.action == "back":
        await state.set_state(Booking.time)
        kb = await times_kb(lang, data["service"], data["date"], db)
        await edit_or_send(callback, t(lang, "choose_time"), kb, image="banner_booking")
        await callback.answer()
        return

    phone = data.get("phone") or await db.get_phone(callback.from_user.id)
    booking_id = await db.create_booking(
        callback.from_user.id, data["service"], data["date"], data["time"], phone
    )
    await state.clear()

    if not booking_id:
        await callback.answer(t(lang, "slot_taken"), show_alert=True)
        return

    # Schedule reminder if user has preference set
    rem_min = await db.get_reminder_minutes(callback.from_user.id)
    reminder_line = ""
    if rem_min:
        try:
            slot_dt = datetime.strptime(f"{data['date']} {data['time']}", "%Y-%m-%d %H:%M")
            remind_at = (slot_dt - timedelta(minutes=rem_min)).isoformat()
            await db.add_reminder(booking_id, callback.from_user.id, remind_at)
            reminder_line = t(lang, "reminder_line_set", time=reminder_label(lang, rem_min))
        except Exception:
            reminder_line = t(lang, "reminder_line_none")
    else:
        reminder_line = t(lang, "reminder_line_none")

    text = t(
        lang,
        "booking_confirmed",
        booking_id=booking_id,
        service=service_name(lang, data["service"]),
        date=data["date"],
        time=data["time"],
        reminder_line=reminder_line,
    )

    from config import ADMIN_ID as _AID
    is_admin = _AID != 0 and callback.from_user.id == _AID
    await edit_or_send(
        callback, text, main_menu_kb(lang, is_admin=is_admin), image="banner_confirmed"
    )

    # Notify admin
    if ADMIN_ID and callback.from_user.id != ADMIN_ID:
        try:
            user = callback.from_user
            username_str = f"@{user.username}" if user.username else str(user.id)
            admin_text = t(
                "ru",
                "admin_notify_booking",
                user=username_str,
                service=service_name("ru", data["service"]),
                date=data["date"],
                time=data["time"],
                phone=phone or "—",
                booking_id=booking_id,
            )
            await callback.bot.send_message(ADMIN_ID, admin_text)
        except Exception:
            pass

    await callback.answer()
