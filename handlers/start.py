from __future__ import annotations

from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from config import ADMIN_ID
from database import Database
from handlers.my_bookings import render_bookings
from keyboards import LangCB, NavCB, lang_kb, main_menu_kb, services_kb
from locales import t
from states import Booking
from utils import edit_or_send, send_to_chat

router = Router()


def _is_admin(user_id: int) -> bool:
    return ADMIN_ID != 0 and user_id == ADMIN_ID


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext, db: Database) -> None:
    await state.clear()
    username = message.from_user.username or ""
    await db.save_user(message.from_user.id, username)
    await send_to_chat(message, t("ru", "welcome"), lang_kb(), image="banner_welcome")


@router.callback_query(LangCB.filter())
async def cb_lang(
    callback: CallbackQuery,
    callback_data: LangCB,
    db: Database,
    state: FSMContext,
) -> None:
    lang = callback_data.code
    await db.set_lang(callback.from_user.id, lang)
    await state.clear()
    await callback.answer(t(lang, "lang_set"))
    is_admin = _is_admin(callback.from_user.id)
    await edit_or_send(
        callback,
        t(lang, "main_menu"),
        main_menu_kb(lang, is_admin=is_admin),
        image="banner_menu",
    )


@router.callback_query(NavCB.filter())
async def cb_nav(
    callback: CallbackQuery,
    callback_data: NavCB,
    db: Database,
    state: FSMContext,
) -> None:
    action = callback_data.action
    lang = await db.get_lang(callback.from_user.id)
    is_admin = _is_admin(callback.from_user.id)

    if action == "back_to_menu":
        await state.clear()
        await edit_or_send(
            callback,
            t(lang, "main_menu"),
            main_menu_kb(lang, is_admin=is_admin),
            image="banner_menu",
        )

    elif action == "change_lang":
        await state.clear()
        await edit_or_send(callback, t("ru", "welcome"), lang_kb(), image="banner_welcome")

    elif action == "book":
        await state.set_state(Booking.service)
        await edit_or_send(
            callback,
            t(lang, "choose_service"),
            services_kb(lang),
            image="banner_booking",
        )

    elif action == "my_bookings":
        await state.clear()
        await render_bookings(callback, lang, db)

    elif action == "settings":
        from handlers.settings import _show_settings
        await state.clear()
        await _show_settings(callback, lang, db)

    elif action == "admin":
        if is_admin:
            from keyboards import admin_menu_kb
            await edit_or_send(
                callback,
                t(lang, "admin_panel"),
                admin_menu_kb(lang),
                image="banner_admin",
            )

    await callback.answer()
