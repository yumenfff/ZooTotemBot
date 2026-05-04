from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder


def get_start_keyboard(has_previous_result: bool = False) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    builder.row(
        InlineKeyboardButton(
            text="✅ Начать викторину",
            callback_data="quiz:start",
        )
    )

    if has_previous_result:
        builder.row(
            InlineKeyboardButton(
                text="📋 Мой последний результат",
                callback_data="result:last",
            )
        )
        builder.row(
            InlineKeyboardButton(
                text="📤 Поделиться результатом",
                callback_data="result:share_from_menu",
            )
        )
        builder.row(
            InlineKeyboardButton(
                text="✍️ Оставить отзыв",
                callback_data="feedback:start_from_menu",
            )
        )

    builder.row(
        InlineKeyboardButton(
            text="❤️ Узнать об опеке",
            callback_data="adoption:info",
        )
    )

    return builder.as_markup()


def get_main_menu_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    builder.row(
        InlineKeyboardButton(
            text="🏠 Главное меню",
            callback_data="menu:main",
        )
    )

    return builder.as_markup()
