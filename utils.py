from __future__ import annotations

import os
from typing import Optional

from aiogram.types import CallbackQuery, FSInputFile, InputMediaPhoto, Message

IMAGES_DIR = "images"


def get_image(name: str) -> Optional[FSInputFile]:
    for ext in ("jpg", "jpeg", "png"):
        path = os.path.join(IMAGES_DIR, f"{name}.{ext}")
        if os.path.exists(path):
            return FSInputFile(path)
    return None


async def edit_or_send(
    callback: CallbackQuery,
    text: str,
    reply_markup,
    image: str = None,
) -> None:
    """Edit the existing message or replace it, optionally with a photo."""
    msg = callback.message
    photo = get_image(image) if image else None

    try:
        if photo:
            if msg.photo:
                await msg.edit_media(
                    InputMediaPhoto(media=photo, caption=text, parse_mode="HTML"),
                    reply_markup=reply_markup,
                )
            else:
                await msg.delete()
                await msg.answer_photo(photo, caption=text, reply_markup=reply_markup)
        else:
            if msg.photo:
                await msg.edit_caption(caption=text, reply_markup=reply_markup)
            else:
                await msg.edit_text(text, reply_markup=reply_markup)
    except Exception:
        if photo:
            await msg.answer_photo(photo, caption=text, reply_markup=reply_markup)
        else:
            await msg.answer(text, reply_markup=reply_markup)


async def send_to_chat(
    message: Message,
    text: str,
    reply_markup=None,
    image: str = None,
) -> None:
    """Send a new message to the chat, optionally with a photo."""
    photo = get_image(image) if image else None
    if photo:
        await message.answer_photo(photo, caption=text, reply_markup=reply_markup)
    else:
        await message.answer(text, reply_markup=reply_markup)
