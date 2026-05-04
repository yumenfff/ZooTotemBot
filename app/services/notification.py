import logging

from aiogram import Bot
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.config import settings

logger = logging.getLogger(__name__)


def get_admin_notification_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="🔧 Меню админа",
            callback_data="admin:menu",
        )
    )
    return builder.as_markup()


async def notify_admin_new_feedback(
        bot: Bot,
        user_id: int,
        username: str | None,
        first_name: str,
        message_text: str,
) -> None:
    user_mention = f"@{username}" if username else first_name

    text = (
        f"💬 <b>Новый отзыв!</b>\n\n"
        f"👤 От: {user_mention} (ID: <code>{user_id}</code>)\n\n"
        f"📝 {message_text}"
    )

    try:
        await bot.send_message(
            chat_id=settings.ADMIN_ID,
            text=text,
            reply_markup=get_admin_notification_keyboard(),
        )
    except Exception as e:
        logger.error(f"Не удалось отправить уведомление о отзыве админу: {e}")


async def notify_admin_contact_request(
        bot: Bot,
        user_id: int,
        username: str | None,
        first_name: str,
        animal_name: str,
) -> None:
    user_mention = f"@{username}" if username else first_name

    text = (
        f"🔔 <b>Заявка на связь с админом!</b>\n\n"
        f"👤 Пользователь: {user_mention} (ID: <code>{user_id}</code>)\n"
        f"🐾 Тотемное животное: <b>{animal_name}</b>\n\n"
        f"Пользователь хочет узнать подробнее о программе опеки."
    )

    try:
        await bot.send_message(
            chat_id=settings.ADMIN_ID,
            text=text,
            reply_markup=get_admin_notification_keyboard(),
        )
    except Exception as e:
        logger.error(f"Не удалось отправить заявку на связь админу: {e}")


async def notify_admin_bot_error(
        bot: Bot,
        error: Exception,
        context: str = "",
) -> None:
    text = (
        f"🚨 <b>Ошибка в боте!</b>\n\n"
        f"📍 Контекст: {context}\n"
        f"❌ Ошибка: <code>{type(error).__name__}: {error}</code>"
    )

    try:
        await bot.send_message(
            chat_id=settings.ADMIN_ID,
            text=text,
            reply_markup=get_admin_notification_keyboard(),
        )
    except Exception as e:
        logger.error(f"Не удалось отправить уведомление об ошибке: {e}")
