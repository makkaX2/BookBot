from __future__ import annotations

import re

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Contact, Message

from database import Database
from keyboards import (
    ReminderCB,
    SettingsCB,
    lang_kb,
    main_menu_kb,
    phone_request_kb,
    remove_kb,
    reminder_kb,
    settings_kb,
)
from locales import REMINDER_OPTIONS, reminder_label, t
from states import Settings
from utils import edit_or_send

router = Router()

_PHONE_RE = re.compile(r"^\+?[\d\s\-]{7,15}$")


def _clean_phone(raw: str) -> str:
    return re.sub(r"[\s\-]", "", raw)


async def _show_settings(callback: CallbackQuery, lang: str, db: Database) -> None:
    user = await db.get_user(callback.from_user.id)
    phone = (user or {}).get("phone") or t(lang, "phone_none")
    rem_min = (user or {}).get("reminder_minutes")
    reminder = reminder_label(lang, rem_min)
    await edit_or_send(
        callback,
        t(lang, "settings_menu", phone=phone, reminder=reminder),
        settings_kb(lang),
        image="banner_settings",
    )


@router.callback_query(SettingsCB.filter())
async def settings_menu(
    callback: CallbackQuery,
    callback_data: SettingsCB,
    db: Database,
    state: FSMContext,
) -> None:
    lang = await db.get_lang(callback.from_user.id)
    action = callback_data.action

    if action == "back":
        from config import ADMIN_ID
        is_admin = ADMIN_ID != 0 and callback.from_user.id == ADMIN_ID
        await edit_or_send(
            callback,
            t(lang, "main_menu"),
            main_menu_kb(lang, is_admin=is_admin),
            image="banner_menu",
        )

    elif action == "lang":
        await state.clear()
        await edit_or_send(callback, t("ru", "welcome"), lang_kb(), image="banner_welcome")

    elif action == "phone":
        await state.set_state(Settings.phone)
        await callback.message.answer(t(lang, "ask_phone"), reply_markup=phone_request_kb(lang))

    elif action == "reminder":
        user = await db.get_user(callback.from_user.id)
        rem_min = (user or {}).get("reminder_minutes")
        current = reminder_label(lang, rem_min)
        await edit_or_send(
            callback,
            t(lang, "reminder_menu", current=current),
            reminder_kb(lang),
            image="banner_settings",
        )

    await callback.answer()


@router.callback_query(ReminderCB.filter())
async def set_reminder(
    callback: CallbackQuery,
    callback_data: ReminderCB,
    db: Database,
) -> None:
    lang = await db.get_lang(callback.from_user.id)

    if callback_data.value == "_back":
        await _show_settings(callback, lang, db)
        await callback.answer()
        return

    minutes = REMINDER_OPTIONS.get(callback_data.value)
    await db.set_reminder_minutes(callback.from_user.id, minutes)
    label = reminder_label(lang, minutes)
    await callback.answer(t(lang, "reminder_updated", time=label), show_alert=True)
    await _show_settings(callback, lang, db)


@router.message(Settings.phone, F.contact)
async def receive_contact(message: Message, db: Database, state: FSMContext) -> None:
    lang = await db.get_lang(message.from_user.id)
    contact: Contact = message.contact
    phone = _clean_phone(contact.phone_number)
    await db.set_phone(message.from_user.id, phone)
    await state.clear()
    await message.answer(t(lang, "phone_saved"), reply_markup=remove_kb())


@router.message(Settings.phone, F.text)
async def receive_phone_text(message: Message, db: Database, state: FSMContext) -> None:
    lang = await db.get_lang(message.from_user.id)
    raw = message.text.strip()
    if not _PHONE_RE.match(raw):
        await message.answer(t(lang, "phone_invalid"))
        return
    phone = _clean_phone(raw)
    await db.set_phone(message.from_user.id, phone)
    await state.clear()
    await message.answer(t(lang, "phone_saved"), reply_markup=remove_kb())
