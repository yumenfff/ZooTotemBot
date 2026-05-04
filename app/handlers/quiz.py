import logging

from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.data.questions import QUESTIONS
from app.states.quiz_states import QuizStates

from app.database.connection import async_session_maker
from app.database.repositories.animal_repo import AnimalRepository
from app.services.command_ui import send_replacing_last_bot_message
from app.services.scoring import ScoringService

logger = logging.getLogger(__name__)

router = Router()


def get_question_keyboard(question_index: int) -> InlineKeyboardMarkup:
    question = QUESTIONS[question_index]
    builder = InlineKeyboardBuilder()

    for i, option in enumerate(question["options"]):
        builder.row(
            InlineKeyboardButton(
                text=option["text"],
                callback_data=f"quiz:answer:{question_index}:{i}",
            )
        )

    builder.row(
        InlineKeyboardButton(
            text="❌ Выйти из викторины",
            callback_data="quiz:exit",
        )
    )

    return builder.as_markup()


async def send_question(
        target: Message | CallbackQuery,
        question_index: int,
        state: FSMContext,
) -> None:
    question = QUESTIONS[question_index]
    total = len(QUESTIONS)

    text = (
        f"<b>Вопрос {question_index + 1} из {total}</b>\n\n"
        f"{question['text']}"
    )

    keyboard = get_question_keyboard(question_index)

    if isinstance(target, CallbackQuery):
        sent = await send_replacing_last_bot_message(
            target.message,
            state,
            text=text,
            reply_markup=keyboard,
        )
    else:
        sent = await send_replacing_last_bot_message(
            target,
            state,
            text=text,
            reply_markup=keyboard,
        )

    await state.set_state(QuizStates.answering)
    await state.update_data(current_question=question_index)


@router.callback_query(F.data == "quiz:start")
async def quiz_start(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()

    async with async_session_maker() as session:
        animal_repo = AnimalRepository(session)
        animals = await animal_repo.get_all_active()

    if not animals:
        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(
                text="🏠 Главное меню",
                callback_data="menu:main",
            )
        )
        await callback.message.edit_text(
            "😔 К сожалению, животные пока не добавлены в базу. "
            "Попробуйте позже!",
            reply_markup=builder.as_markup(),
        )
        return

    await state.clear()
    await state.update_data(
        current_question=0,
        answers=[],
        trait_scores={},
    )

    await send_question(callback, question_index=0, state=state)


@router.callback_query(
    QuizStates.answering,
    F.data.startswith("quiz:answer:"),
)
async def quiz_answer(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()

    parts = callback.data.split(":")
    question_index = int(parts[2])
    option_index = int(parts[3])

    data = await state.get_data()
    answers: list = data.get("answers", [])

    question = QUESTIONS[question_index]
    selected_option = question["options"][option_index]
    weights: dict[str, int] = selected_option["weights"]

    answers.append({
        "question_index": question_index,
        "option_index": option_index,
        "weights": weights,
    })

    trait_scores = ScoringService.calculate_scores(
        [answer["weights"] for answer in answers]
    )

    await state.update_data(
        trait_scores=trait_scores,
        answers=answers,
    )

    next_index = question_index + 1

    if next_index < len(QUESTIONS):
        await send_question(callback, question_index=next_index, state=state)
    else:
        await finish_quiz(callback, state)


@router.callback_query(F.data == "quiz:exit")
async def quiz_exit(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    await state.clear()

    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="🔁 Начать заново",
            callback_data="quiz:start",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="🏠 Главное меню",
            callback_data="menu:main",
        )
    )

    await send_replacing_last_bot_message(
        callback.message,
        state,
        text="Викторина прервана. Все ответы сброшены. 🚪\n\n"
             "Возвращайся когда будешь готов!",
        reply_markup=builder.as_markup(),
    )


async def finish_quiz(callback: CallbackQuery, state: FSMContext) -> None:
    from app.handlers.result import show_result

    data = await state.get_data()
    trait_scores = data.get("trait_scores", {})

    await show_result(
        callback=callback,
        state=state,
        trait_scores=trait_scores,
    )
