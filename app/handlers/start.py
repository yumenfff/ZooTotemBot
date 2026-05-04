import logging

from aiogram import Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.database.connection import async_session_maker
from app.database.repositories.user_repo import UserRepository
from app.database.repositories.quiz_repo import QuizRepository
from app.keyboards.main_menu import get_start_keyboard
from app.services.command_ui import send_replacing_last_bot_message

logger = logging.getLogger(__name__)

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:

    async with async_session_maker() as session:
        user_repo = UserRepository(session)
        quiz_repo = QuizRepository(session)

        user = await user_repo.get_or_create(
            user_id=message.from_user.id,
            first_name=message.from_user.first_name,
            username=message.from_user.username,
            language_code=message.from_user.language_code,
        )

        last_result = await quiz_repo.get_last_result(user.id)

    first_name = message.from_user.first_name

    if last_result is None:
        text = (
            f"Привет, <b>{first_name}</b>!\n\n"
            "🤔 Ты когда-нибудь задумывался, какое животное отражает твой характер?\n\n"
            "Мы подготовили для тебя тест, который определит твоё тотемное животное"
            " среди обитателей Московского зоопарка.\n\n"
            "🎁 В конце — персональный результат и подарок!\n\n"
            "Поехали? 🚀"
        )
    else:
        text = (
            f"С возвращением, <b>{first_name}</b>! 🐾\n\n"
            "Рады снова тебя видеть в викторине.\n\n"
            "Мы подготовили для тебя тест, "
            "который определит твоё тотемное животное "
            "среди обитателей Московского зоопарка.\n\n"
            "Хочешь пройти его ещё раз или посмотреть свой прошлый результат?"
        )

    await send_replacing_last_bot_message(
        message,
        state,
        text=text,
        reply_markup=get_start_keyboard(has_previous_result=last_result is not None),
    )


@router.message(Command("help"))
async def cmd_help(message: Message, state: FSMContext) -> None:
    text = (
        "📖 <b>Справка по боту</b>\n\n"
        "Этот бот поможет узнать твоё тотемное животное среди обитателей "
        "Московского зоопарка.\n\n"
        "<b>Доступные команды:</b>\n"
        "/start — главное меню\n"
        "/feedback — оставить отзыв\n"
        "/info — информация о программе опеки\n"
        "/help — эта справка\n\n"
        "По любым вопросам о программе опеки нажми "
        "<b>«Написать админу»</b> в меню результата."
    )

    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="🏠 Главное меню",
            callback_data="menu:main",
        )
    )

    await send_replacing_last_bot_message(
        message,
        state,
        text=text,
        reply_markup=builder.as_markup(),
    )
