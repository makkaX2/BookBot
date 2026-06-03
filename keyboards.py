from __future__ import annotations

from datetime import date, timedelta
from typing import TYPE_CHECKING

from aiogram.filters.callback_data import CallbackData
from aiogram.types import (
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

from locales import REMINDER_OPTIONS, STRINGS, t

if TYPE_CHECKING:
    from database import Database

# ── Services ──────────────────────────────────────────────────────────────────

SERVICES = ["option_a", "option_b", "option_c"]

TIME_SLOTS = [
    "09:00", "10:00", "11:00", "12:00", "13:00",
    "14:00", "15:00", "16:00", "17:00", "18:00",
]

# ── Callback data ──────────────────────────────────────────────────────────────

class LangCB(CallbackData, prefix="lang"):
    code: str

class NavCB(CallbackData, prefix="nav"):
    action: str

class SvcCB(CallbackData, prefix="svc"):
    key: str

class DateCB(CallbackData, prefix="dt"):
    value: str

class TimeCB(CallbackData, prefix="tm"):
    value: str
    taken: int = 0

class ConfirmCB(CallbackData, prefix="cf"):
    action: str

class CancelBkCB(CallbackData, prefix="cbk"):
    booking_id: str

class SettingsCB(CallbackData, prefix="set"):
    action: str

class ReminderCB(CallbackData, prefix="rem"):
    value: str  # off | 30min | 1h | 2h | 24h

class AdminCB(CallbackData, prefix="adm"):
    action: str  # stats | dates | bookings | back

class AdminDateCB(CallbackData, prefix="adate"):
    value: str  # ISO date or "_back"

class AdminBkCB(CallbackData, prefix="abk"):
    booking_id: str  # booking_id or "_back"

# ── Helpers ────────────────────────────────────────────────────────────────────

def service_name(lang: str, key: str) -> str:
    return t(lang, f"service_{key}")


def _date_label(lang: str, d: date, idx: int) -> str:
    if idx == 0:
        return f"{t(lang, 'today')} {d.strftime('%d.%m')}"
    if idx == 1:
        return f"{t(lang, 'tomorrow')} {d.strftime('%d.%m')}"
    wd = STRINGS.get(lang, STRINGS["ru"])["weekdays"][d.weekday()]
    return f"{d.strftime('%d.%m')} {wd}"

# ── User keyboards ─────────────────────────────────────────────────────────────

def lang_kb() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="🇷🇺 Русский",  callback_data=LangCB(code="ru"))
    b.button(text="🇱🇻 Latviešu", callback_data=LangCB(code="lv"))
    b.adjust(2)
    return b.as_markup()


def main_menu_kb(lang: str, is_admin: bool = False) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text=t(lang, "btn_book"),        callback_data=NavCB(action="book"))
    b.button(text=t(lang, "btn_my_bookings"), callback_data=NavCB(action="my_bookings"))
    b.button(text=t(lang, "btn_settings"),    callback_data=NavCB(action="settings"))
    b.button(text=t(lang, "btn_change_lang"), callback_data=NavCB(action="change_lang"))
    if is_admin:
        b.button(text=t(lang, "btn_admin_panel"), callback_data=NavCB(action="admin"))
    b.adjust(1)
    return b.as_markup()


def services_kb(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for svc in SERVICES:
        b.button(text=t(lang, f"service_{svc}"), callback_data=SvcCB(key=svc))
    b.button(text=t(lang, "btn_back"), callback_data=SvcCB(key="_back"))
    b.adjust(1, 1, 1, 1)
    return b.as_markup()


async def dates_kb(lang: str, db: "Database") -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    today = date.today()
    blocked = await db.get_blocked_dates()
    shown = 0
    for i in range(14):
        d = today + timedelta(days=i)
        if d.isoformat() in blocked:
            continue
        b.button(
            text=_date_label(lang, d, i),
            callback_data=DateCB(value=d.isoformat()),
        )
        shown += 1
    b.button(text=t(lang, "btn_back"), callback_data=DateCB(value="_back"))
    # 2 per row, back on its own row
    rows = [2] * (shown // 2) + ([1] if shown % 2 else []) + [1]
    b.adjust(*rows)
    return b.as_markup()


async def times_kb(
    lang: str, service: str, date_val: str, db: "Database"
) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for slot in TIME_SLOTS:
        taken = await db.is_slot_taken(service, date_val, slot)
        b.button(
            text=f"🔴 {slot}" if taken else f"🟢 {slot}",
            callback_data=TimeCB(value=slot, taken=int(taken)),
        )
    b.button(text=t(lang, "btn_back"), callback_data=TimeCB(value="_back", taken=0))
    b.adjust(5, 5, 1)
    return b.as_markup()


def confirm_kb(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text=t(lang, "btn_confirm"), callback_data=ConfirmCB(action="yes"))
    b.button(text=t(lang, "btn_back"),    callback_data=ConfirmCB(action="back"))
    b.adjust(1)
    return b.as_markup()


def cancel_bookings_kb(lang: str, bookings: list[dict]) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for bk in bookings:
        svc = t(lang, f"service_{bk['service']}")
        label = f"🗑 {svc} — {bk['date']} {bk['time_slot']}"
        b.button(text=label, callback_data=CancelBkCB(booking_id=bk["booking_id"]))
    b.button(text=t(lang, "btn_back"), callback_data=CancelBkCB(booking_id="_back"))
    b.adjust(1)
    return b.as_markup()


def phone_request_kb(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=t(lang, "btn_share_contact"), request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def remove_kb() -> ReplyKeyboardRemove:
    return ReplyKeyboardRemove()


# ── Settings keyboards ─────────────────────────────────────────────────────────

def settings_kb(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text=t(lang, "btn_set_phone"),    callback_data=SettingsCB(action="phone"))
    b.button(text=t(lang, "btn_set_reminder"), callback_data=SettingsCB(action="reminder"))
    b.button(text=t(lang, "btn_change_lang"),  callback_data=SettingsCB(action="lang"))
    b.button(text=t(lang, "btn_back"),         callback_data=SettingsCB(action="back"))
    b.adjust(1)
    return b.as_markup()


def reminder_kb(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text=t(lang, "btn_rem_off"),   callback_data=ReminderCB(value="off"))
    b.button(text=t(lang, "btn_rem_30min"), callback_data=ReminderCB(value="30min"))
    b.button(text=t(lang, "btn_rem_1h"),    callback_data=ReminderCB(value="1h"))
    b.button(text=t(lang, "btn_rem_2h"),    callback_data=ReminderCB(value="2h"))
    b.button(text=t(lang, "btn_rem_24h"),   callback_data=ReminderCB(value="24h"))
    b.button(text=t(lang, "btn_back"),      callback_data=ReminderCB(value="_back"))
    b.adjust(1, 2, 2, 1)
    return b.as_markup()


# ── Admin keyboards ────────────────────────────────────────────────────────────

def admin_menu_kb(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text=t(lang, "btn_adm_stats"),    callback_data=AdminCB(action="stats"))
    b.button(text=t(lang, "btn_adm_dates"),    callback_data=AdminCB(action="dates"))
    b.button(text=t(lang, "btn_adm_bookings"), callback_data=AdminCB(action="bookings"))
    b.button(text=t(lang, "btn_back"),         callback_data=AdminCB(action="back"))
    b.adjust(1)
    return b.as_markup()


def admin_dates_kb(lang: str, blocked: set) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    today = date.today()
    for i in range(14):
        d = today + timedelta(days=i)
        iso = d.isoformat()
        icon = "🔴" if iso in blocked else "🟢"
        label = f"{icon} {d.strftime('%d.%m')}"
        b.button(text=label, callback_data=AdminDateCB(value=iso))
    b.button(text=t(lang, "btn_back"), callback_data=AdminDateCB(value="_back"))
    b.adjust(4, 4, 4, 2, 1)
    return b.as_markup()


def admin_bookings_kb(lang: str, bookings: list[dict]) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for bk in bookings:
        svc = t(lang, f"service_{bk['service']}")
        label = f"🗑 {svc} {bk['date']} {bk['time_slot']}"
        b.button(text=label, callback_data=AdminBkCB(booking_id=bk["booking_id"]))
    b.button(text=t(lang, "btn_back"), callback_data=AdminBkCB(booking_id="_back"))
    b.adjust(1)
    return b.as_markup()
