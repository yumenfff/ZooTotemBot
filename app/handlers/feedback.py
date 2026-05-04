import logging

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardButton, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.database.connection import async_session_maker
from app.database.repositories.feedback_repo import FeedbackRepository
from app.services.command_ui import send_replacing_last_bot_message, track_bot_message
from app.services.notification import notify_admin_new_feedback
from app.states.quiz_states import FeedbackStates

logger = logging.getLogger(__name__)

router = Router()


def get_feedback_cancel_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="❌ Отмена", callback_data="feedback:cancel")
    )
    return builder.as_markup()


async def _safe_edit(callback: CallbackQuery, state: FSMContext, text: str, keyboard):
    return await send_replacing_last_bot_message(
        callback.message,
        state,
        text=text,
        reply_markup=keyboard,
    )


@router.callback_query(F.data == "feedback:start")
async def feedback_start_callback(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    await state.set_state(FeedbackStates.waiting_for_text)
    await state.update_data(feedback_from_menu=False)

    await _safe_edit(
        callback,
        state,
        "✍️ <b>Оставьте отзыв</b>\n\n"
        "Напишите, что вам понравилось или что можно улучшить. "
        "Мы ценим каждое мнение!\n\n"
        "<i>Для отмены нажмите кнопку ниже.</i>",
        get_feedback_cancel_keyboard(),
    )


@router.callback_query(F.data == "feedback:start_from_menu")
async def feedback_start_from_menu(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    await state.set_state(FeedbackStates.waiting_for_text)
    await state.update_data(feedback_from_menu=True)

    await _safe_edit(
        callback,
        state,
        "✍️ <b>Оставьте отзыв</b>\n\n"
        "Напишите, что вам понравилось или что можно улучшить. "
        "Мы ценим каждое мнение!\n\n"
        "<i>Для отмены нажмите кнопку ниже.</i>",
        get_feedback_cancel_keyboard(),
    )


@router.message(Command("feedback"))
async def cmd_feedback(message: Message, state: FSMContext) -> None:
    await state.set_state(FeedbackStates.waiting_for_text)
    await state.update_data(feedback_from_menu=True)

    await send_replacing_last_bot_message(
        message,
        state,
        text=(
            "✍️ <b>Оставьте отзыв</b>\n\n"
            "Напишите, что вам понравилось или что можно улучшить. "
            "Мы ценим каждое мнение!\n\n"
        ),
        reply_markup=get_feedback_cancel_keyboard(),
    )


@router.callback_query(F.data == "feedback:cancel")
async def feedback_cancel(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    data = await state.get_data()
    from_menu = data.get("feedback_from_menu", False)

    builder = InlineKeyboardBuilder()
    if from_menu:
        builder.row(InlineKeyboardButton(text="🏠 Главное меню", callback_data="menu:main"))
    else:
        builder.row(InlineKeyboardButton(text="◀️ Назад к результату", callback_data="result:last"))

    sent = await _safe_edit(
        callback,
        state,
        "Отзыв отменён. Возвращайся, когда будешь готов! 😊",
        builder.as_markup(),
    )
    await state.clear()
    if sent is not None:
        await track_bot_message(state, sent)


@router.message(FeedbackStates.waiting_for_text)
async def feedback_receive_text(message: Message, state: FSMContext) -> None:
    if not message.text or len(message.text.strip()) < 5:
        sent = await message.answer(
            "Пожалуйста, напишите более подробный отзыв (минимум 5 символов).",
            reply_markup=get_feedback_cancel_keyboard(),
        )
        await track_bot_message(state, sent)
        return

    if len(message.text) > 1000:
        sent = await message.answer(
            "Отзыв слишком длинный. Пожалуйста, уложитесь в 1000 символов.",
            reply_markup=get_feedback_cancel_keyboard(),
        )
        await track_bot_message(state, sent)
        return

    async with async_session_maker() as session:
        feedback_repo = FeedbackRepository(session)
        await feedback_repo.create(
            user_id=message.from_user.id,
            message=message.text.strip(),
        )

    data = await state.get_data()
    from_menu = data.get("feedback_from_menu", False)


    bot = message.bot
    if bot is None:
        logger.warning("Bot instance is unavailable in feedback_receive_text")
        return

    user = message.from_user
    await notify_admin_new_feedback(
        bot=bot,
        user_id=user.id,
        username=user.username,
        first_name=user.first_name,
        message_text=message.text.strip(),
    )

    builder = InlineKeyboardBuilder()
    if from_menu:
        builder.row(InlineKeyboardButton(text="🏠 Главное меню", callback_data="menu:main"))
    else:
        builder.row(InlineKeyboardButton(text="◀️ Назад к результату", callback_data="result:last"))

    sent = await send_replacing_last_bot_message(
        message,
        state,
        text=(
        "✅ <b>Спасибо за отзыв!</b>\n\n"
        "Мы обязательно его прочитаем и учтём при улучшении бота."
        ),
        reply_markup=builder.as_markup(),
    )
    await state.clear()
    await track_bot_message(state, sent)
