from __future__ import annotations

import logging
from typing import Optional

from aiogram.fsm.context import FSMContext
from aiogram.types import InlineKeyboardMarkup, Message

logger = logging.getLogger(__name__)

LAST_BOT_MESSAGE_ID_KEY = "last_bot_message_id"
_LAST_BOT_MESSAGE_BY_CHAT: dict[int, list[int]] = {}


def _extract_tracked_message_ids(value: object) -> list[int]:
    if isinstance(value, int):
        return [value]
    if isinstance(value, list):
        return [item for item in value if isinstance(item, int)]
    return []


async def send_replacing_last_bot_message(
    message: Message,
    state: FSMContext,
    *,
    text: str,
    reply_markup: Optional[InlineKeyboardMarkup] = None,
    photo: Optional[str] = None,
) -> Message:
    data = await state.get_data()
    tracked_ids = _extract_tracked_message_ids(data.get(LAST_BOT_MESSAGE_ID_KEY))
    if not tracked_ids:
        tracked_ids = _LAST_BOT_MESSAGE_BY_CHAT.get(message.chat.id, [])

    for tracked_id in dict.fromkeys(tracked_ids):
        try:
            await message.bot.delete_message(
                chat_id=message.chat.id,
                message_id=tracked_id,
            )
        except Exception as exc:
            logger.debug("Could not delete previous bot message %s: %s", tracked_id, exc)

    if photo:
        sent = await message.answer_photo(
            photo=photo,
            caption=text,
            reply_markup=reply_markup,
        )
    else:
        sent = await message.answer(
            text=text,
            reply_markup=reply_markup,
        )

    await state.update_data(**{LAST_BOT_MESSAGE_ID_KEY: [sent.message_id]})
    _LAST_BOT_MESSAGE_BY_CHAT[message.chat.id] = [sent.message_id]
    return sent


async def track_bot_message(state: FSMContext, sent: Message) -> None:
    data = await state.get_data()
    tracked_ids = _extract_tracked_message_ids(data.get(LAST_BOT_MESSAGE_ID_KEY))
    tracked_ids.append(sent.message_id)
    tracked_ids = tracked_ids[-5:]
    await state.update_data(**{LAST_BOT_MESSAGE_ID_KEY: tracked_ids})
    _LAST_BOT_MESSAGE_BY_CHAT[sent.chat.id] = tracked_ids
