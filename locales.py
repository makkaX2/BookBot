from __future__ import annotations

STRINGS: dict[str, dict] = {
    "ru": {
        # ── Welcome / language ────────────────────────────────────────────────
        "welcome": (
            "👋 <b>Добро пожаловать!</b>\n"
            "Выберите язык / Izvēlieties valodu:"
        ),
        "lang_set": "✅ Язык: Русский",

        # ── Main menu ─────────────────────────────────────────────────────────
        "main_menu": (
            "🏠 <b>Главное меню</b>\n\n"
            "Выберите действие:"
        ),
        "btn_book":         "📅 Забронировать",
        "btn_my_bookings":  "📋 Мои бронирования",
        "btn_settings":     "⚙️ Настройки",
        "btn_admin_panel":  "🔐 Панель администратора",
        "btn_change_lang":  "🌐 Сменить язык",
        "btn_back":         "← Назад",
        "btn_confirm":      "✅ Подтвердить",
        "btn_skip":         "⏩ Пропустить",
        "btn_contact_admin":"💬 Написать администратору",

        # ── Booking flow ──────────────────────────────────────────────────────
        "choose_service": "🗂 <b>Выберите тип бронирования:</b>",
        "choose_date":    "📆 <b>Выберите дату:</b>",
        "choose_time":    "⏰ <b>Выберите время:</b>\n🔴 — занято",
        "booking_summary": (
            "📋 <b>Подтвердите бронирование:</b>\n\n"
            "🗂 Тип: <b>{service}</b>\n"
            "📅 Дата: <b>{date}</b>\n"
            "⏰ Время: <b>{time}</b>\n"
            "📞 Телефон: <b>{phone}</b>"
        ),
        "booking_confirmed": (
            "✅ <b>Бронирование подтверждено!</b>\n\n"
            "🆔 ID: <code>{booking_id}</code>\n"
            "🗂 {service}\n"
            "📅 {date} в {time}\n"
            "{reminder_line}\n\n"
            "До встречи! 👋"
        ),
        "reminder_line_set":  "🔔 Напоминание: за {time}",
        "reminder_line_none": "💡 Настройте напоминание в <b>Настройках</b>",
        "slot_taken":     "❌ Это время уже занято. Выберите другое.",
        "date_unavailable": "❌ Выбранная дата недоступна.",

        # ── Phone step ────────────────────────────────────────────────────────
        "ask_phone": (
            "📞 <b>Укажите номер телефона</b>\n\n"
            "Нажмите кнопку ниже или введите номер вручную\n"
            "<i>Формат: +37112345678</i>"
        ),
        "btn_share_contact": "📲 Поделиться номером",
        "phone_saved":   "✅ Номер сохранён",
        "phone_invalid": "❌ Неверный формат. Введите номер в формате +37112345678",
        "phone_none":    "не указан",

        # ── My bookings ───────────────────────────────────────────────────────
        "no_bookings":        "📭 <b>У вас нет активных бронирований</b>\n\nНажмите «Забронировать», чтобы создать новое.",
        "my_bookings_header": "📋 <b>Ваши бронирования:</b>\n\n",
        "booking_item":       "📌 <code>{booking_id}</code>\n"
                              "   🗂 {service}\n"
                              "   📅 {date} в {time}\n",
        "cancel_hint":        "\n🗑 Нажмите на бронирование, чтобы <b>отменить</b>:",
        "booking_cancelled":  "✅ Бронирование <code>{booking_id}</code> отменено.",

        # ── Settings ──────────────────────────────────────────────────────────
        "settings_menu": (
            "⚙️ <b>Настройки</b>\n\n"
            "📞 Телефон: <b>{phone}</b>\n"
            "🔔 Напоминание: <b>{reminder}</b>"
        ),
        "btn_set_phone":    "📞 Изменить телефон",
        "btn_set_reminder": "🔔 Напоминание",
        "reminder_menu": (
            "🔔 <b>Напоминание о бронировании</b>\n\n"
            "Текущее: <b>{current}</b>\n\n"
            "Выберите, за сколько времени напомнить:"
        ),
        "btn_rem_off":   "🔕 Выключить",
        "btn_rem_30min": "30 минут",
        "btn_rem_1h":    "1 час",
        "btn_rem_2h":    "2 часа",
        "btn_rem_24h":   "24 часа",
        "rem_off":    "выключено",
        "rem_30min":  "30 минут",
        "rem_1h":     "1 час",
        "rem_2h":     "2 часа",
        "rem_24h":    "24 часа",
        "reminder_updated": "✅ Напоминание обновлено: <b>{time}</b>",

        # ── Reminder notification (sent by scheduler) ──────────────────────────
        "reminder_text": (
            "🔔 <b>Напоминание о бронировании!</b>\n\n"
            "🗂 {service}\n"
            "📅 {date} в {time}\n"
            "🆔 <code>{booking_id}</code>\n\n"
            "Ждём вас! 👋"
        ),

        # ── Admin panel ───────────────────────────────────────────────────────
        "admin_panel": "🔐 <b>Панель администратора</b>",
        "btn_adm_stats":    "📊 Статистика",
        "btn_adm_dates":    "📅 Управление датами",
        "btn_adm_bookings": "📋 Все бронирования",
        "admin_stats": (
            "📊 <b>Статистика</b>\n\n"
            "👥 Пользователей: <b>{users}</b>\n"
            "✅ Активных броней: <b>{total_active}</b>\n"
            "📅 На сегодня: <b>{today}</b>\n"
            "❌ Отменено всего: <b>{cancelled}</b>"
        ),
        "admin_dates_header": (
            "📅 <b>Управление датами</b>\n\n"
            "🟢 — доступна  🔴 — заблокирована\n"
            "Нажмите для переключения:"
        ),
        "date_blocked_msg":   "🔴 Дата {date} заблокирована.",
        "date_unblocked_msg": "🟢 Дата {date} открыта.",
        "admin_bookings_header": "📋 <b>Предстоящие бронирования:</b>\n\n",
        "admin_no_bookings":     "📭 Нет предстоящих бронирований.",
        "admin_booking_item": (
            "📌 <code>{booking_id}</code>\n"
            "   👤 {user}\n"
            "   🗂 {service}  📅 {date} {time}\n"
            "   📞 {phone}\n"
        ),
        "admin_cancel_confirm": "✅ Бронирование <code>{booking_id}</code> отменено администратором.",
        "admin_notify_booking": (
            "🔔 <b>Новое бронирование!</b>\n\n"
            "👤 {user}\n"
            "🗂 {service}\n"
            "📅 {date} в {time}\n"
            "📞 {phone}\n"
            "🆔 <code>{booking_id}</code>"
        ),

        # ── Services (neutral) ────────────────────────────────────────────────
        "service_option_a": "🔹 Вариант А",
        "service_option_b": "🔸 Вариант Б",
        "service_option_c": "🔷 Вариант В",

        # ── Dates ─────────────────────────────────────────────────────────────
        "today":    "Сегодня",
        "tomorrow": "Завтра",
        "weekdays": ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"],
    },

    "lv": {
        # ── Welcome / language ────────────────────────────────────────────────
        "welcome": (
            "👋 <b>Добро пожаловать!</b>\n"
            "Выберите язык / Izvēlieties valodu:"
        ),
        "lang_set": "✅ Valoda: Latviešu",

        # ── Main menu ─────────────────────────────────────────────────────────
        "main_menu": (
            "🏠 <b>Galvenā izvēlne</b>\n\n"
            "Izvēlieties darbību:"
        ),
        "btn_book":         "📅 Rezervēt",
        "btn_my_bookings":  "📋 Manas rezervācijas",
        "btn_settings":     "⚙️ Iestatījumi",
        "btn_admin_panel":  "🔐 Administratora panelis",
        "btn_change_lang":  "🌐 Mainīt valodu",
        "btn_back":         "← Atpakaļ",
        "btn_confirm":      "✅ Apstiprināt",
        "btn_skip":         "⏩ Izlaist",
        "btn_contact_admin":"💬 Rakstīt administratoram",

        # ── Booking flow ──────────────────────────────────────────────────────
        "choose_service": "🗂 <b>Izvēlieties rezervācijas veidu:</b>",
        "choose_date":    "📆 <b>Izvēlieties datumu:</b>",
        "choose_time":    "⏰ <b>Izvēlieties laiku:</b>\n🔴 — aizņemts",
        "booking_summary": (
            "📋 <b>Apstipriniet rezervāciju:</b>\n\n"
            "🗂 Veids: <b>{service}</b>\n"
            "📅 Datums: <b>{date}</b>\n"
            "⏰ Laiks: <b>{time}</b>\n"
            "📞 Tālrunis: <b>{phone}</b>"
        ),
        "booking_confirmed": (
            "✅ <b>Rezervācija apstiprināta!</b>\n\n"
            "🆔 ID: <code>{booking_id}</code>\n"
            "🗂 {service}\n"
            "📅 {date} plkst. {time}\n"
            "{reminder_line}\n\n"
            "Uz tikšanos! 👋"
        ),
        "reminder_line_set":  "🔔 Atgādinājums: {time} pirms",
        "reminder_line_none": "💡 Iestatiet atgādinājumu <b>Iestatījumos</b>",
        "slot_taken":     "❌ Šis laiks jau ir aizņemts. Izvēlieties citu.",
        "date_unavailable": "❌ Izvēlētais datums nav pieejams.",

        # ── Phone step ────────────────────────────────────────────────────────
        "ask_phone": (
            "📞 <b>Norādiet tālruņa numuru</b>\n\n"
            "Nospiediet pogu zemāk vai ievadiet numuru manuāli\n"
            "<i>Formāts: +37112345678</i>"
        ),
        "btn_share_contact": "📲 Dalīties ar numuru",
        "phone_saved":   "✅ Numurs saglabāts",
        "phone_invalid": "❌ Nepareizs formāts. Ievadiet numuru formātā +37112345678",
        "phone_none":    "nav norādīts",

        # ── My bookings ───────────────────────────────────────────────────────
        "no_bookings":        "📭 <b>Jums nav aktīvu rezervāciju</b>\n\nNospiediet «Rezervēt», lai izveidotu jaunu.",
        "my_bookings_header": "📋 <b>Jūsu rezervācijas:</b>\n\n",
        "booking_item":       "📌 <code>{booking_id}</code>\n"
                              "   🗂 {service}\n"
                              "   📅 {date} plkst. {time}\n",
        "cancel_hint":        "\n🗑 Nospiediet uz rezervācijas, lai <b>atceltu</b>:",
        "booking_cancelled":  "✅ Rezervācija <code>{booking_id}</code> atcelta.",

        # ── Settings ──────────────────────────────────────────────────────────
        "settings_menu": (
            "⚙️ <b>Iestatījumi</b>\n\n"
            "📞 Tālrunis: <b>{phone}</b>\n"
            "🔔 Atgādinājums: <b>{reminder}</b>"
        ),
        "btn_set_phone":    "📞 Mainīt tālruņa numuru",
        "btn_set_reminder": "🔔 Atgādinājums",
        "reminder_menu": (
            "🔔 <b>Rezervācijas atgādinājums</b>\n\n"
            "Pašreizējais: <b>{current}</b>\n\n"
            "Izvēlieties, cik laiku iepriekš atgādināt:"
        ),
        "btn_rem_off":   "🔕 Izslēgt",
        "btn_rem_30min": "30 minūtes",
        "btn_rem_1h":    "1 stunda",
        "btn_rem_2h":    "2 stundas",
        "btn_rem_24h":   "24 stundas",
        "rem_off":    "izslēgts",
        "rem_30min":  "30 minūtes",
        "rem_1h":     "1 stunda",
        "rem_2h":     "2 stundas",
        "rem_24h":    "24 stundas",
        "reminder_updated": "✅ Atgādinājums atjaunināts: <b>{time}</b>",

        # ── Reminder notification ──────────────────────────────────────────────
        "reminder_text": (
            "🔔 <b>Atgādinājums par rezervāciju!</b>\n\n"
            "🗂 {service}\n"
            "📅 {date} plkst. {time}\n"
            "🆔 <code>{booking_id}</code>\n\n"
            "Gaidām jūs! 👋"
        ),

        # ── Admin panel ───────────────────────────────────────────────────────
        "admin_panel": "🔐 <b>Administratora panelis</b>",
        "btn_adm_stats":    "📊 Statistika",
        "btn_adm_dates":    "📅 Datumu pārvaldība",
        "btn_adm_bookings": "📋 Visas rezervācijas",
        "admin_stats": (
            "📊 <b>Statistika</b>\n\n"
            "👥 Lietotāji: <b>{users}</b>\n"
            "✅ Aktīvās rezervācijas: <b>{total_active}</b>\n"
            "📅 Šodien: <b>{today}</b>\n"
            "❌ Atceltas kopā: <b>{cancelled}</b>"
        ),
        "admin_dates_header": (
            "📅 <b>Datumu pārvaldība</b>\n\n"
            "🟢 — pieejams  🔴 — bloķēts\n"
            "Nospiediet, lai pārslēgtu:"
        ),
        "date_blocked_msg":   "🔴 Datums {date} bloķēts.",
        "date_unblocked_msg": "🟢 Datums {date} atvērts.",
        "admin_bookings_header": "📋 <b>Gaidāmās rezervācijas:</b>\n\n",
        "admin_no_bookings":     "📭 Nav gaidāmu rezervāciju.",
        "admin_booking_item": (
            "📌 <code>{booking_id}</code>\n"
            "   👤 {user}\n"
            "   🗂 {service}  📅 {date} {time}\n"
            "   📞 {phone}\n"
        ),
        "admin_cancel_confirm": "✅ Rezervācija <code>{booking_id}</code> atcelta.",
        "admin_notify_booking": (
            "🔔 <b>Jauna rezervācija!</b>\n\n"
            "👤 {user}\n"
            "🗂 {service}\n"
            "📅 {date} plkst. {time}\n"
            "📞 {phone}\n"
            "🆔 <code>{booking_id}</code>"
        ),

        # ── Services ──────────────────────────────────────────────────────────
        "service_option_a": "🔹 Variants A",
        "service_option_b": "🔸 Variants B",
        "service_option_c": "🔷 Variants C",

        # ── Dates ─────────────────────────────────────────────────────────────
        "today":    "Šodien",
        "tomorrow": "Rīt",
        "weekdays": ["Pr", "Ot", "Tr", "Ce", "Pk", "Se", "Sv"],
    },
}


def t(lang: str, key: str, **kwargs) -> str:
    val = STRINGS.get(lang, STRINGS["ru"]).get(key, key)
    if isinstance(val, list):
        return val  # type: ignore[return-value]
    return val.format(**kwargs) if kwargs else val


REMINDER_OPTIONS: dict[str, int | None] = {
    "off":   None,
    "30min": 30,
    "1h":    60,
    "2h":    120,
    "24h":   1440,
}


def reminder_label(lang: str, minutes: int | None) -> str:
    if minutes is None:
        return t(lang, "rem_off")
    mapping = {30: "rem_30min", 60: "rem_1h", 120: "rem_2h", 1440: "rem_24h"}
    key = mapping.get(minutes, "rem_1h")
    return t(lang, key)
