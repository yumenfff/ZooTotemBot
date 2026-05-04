import logging
import random
from urllib.parse import quote

from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardButton, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.database.connection import async_session_maker
from app.database.repositories.animal_repo import AnimalRepository
from app.database.repositories.contact_request_repo import ContactRequestRepository
from app.database.repositories.quiz_repo import QuizRepository
from app.database.repositories.user_repo import UserRepository
from app.keyboards.main_menu import get_start_keyboard
from app.services.command_ui import send_replacing_last_bot_message, track_bot_message
from app.services.scoring import ScoringService

logger = logging.getLogger(__name__)

router = Router()


def get_result_keyboard(animal_code: str):
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🎁 Забрать подарок", callback_data="result:gift"))
    builder.row(InlineKeyboardButton(text="❤️ Стать опекуном", url="https://moscowzoo.ru/about/guardianship"))
    builder.row(InlineKeyboardButton(text="ℹ️ Подробнее об опеке", callback_data="adoption:info_from_result"))
    builder.row(InlineKeyboardButton(text="📤 Поделиться результатом", callback_data="result:share"))
    builder.row(InlineKeyboardButton(text="💬 Написать админу", callback_data="result:contact"))
    builder.row(InlineKeyboardButton(text="🔄 Пройти викторину ещё раз", callback_data="quiz:start"))
    builder.row(InlineKeyboardButton(text="✍️ Оставить отзыв", callback_data="feedback:start"))
    builder.row(InlineKeyboardButton(text="🏠 Главное меню", callback_data="menu:main"))
    return builder.as_markup()


def build_result_text(animal_name: str, description: str, adoption_text: str) -> str:
    return (
        f"🎉 <b>Твоё тотемное животное — {animal_name}!</b>\n\n"
        f"{description}\n\n"
        f"❤️ <b>Стань опекуном:</b>\n"
        f"{adoption_text}"
    )


def _get_callback_message(callback: CallbackQuery) -> Message | None:
    return callback.message if isinstance(callback.message, Message) else None


async def _edit_or_replace(
        message: Message,
        state: FSMContext,
        text: str,
        keyboard,
        photo_id: str | None = None,
) -> None:
    await send_replacing_last_bot_message(
        message,
        state,
        text=text,
        reply_markup=keyboard,
        photo=photo_id,
    )


async def show_result(
        callback: CallbackQuery,
        state: FSMContext,
        trait_scores: dict[str, int],
) -> None:
    message = _get_callback_message(callback)
    if message is None:
        return

    async with async_session_maker() as session:
        animal_repo = AnimalRepository(session)
        quiz_repo = QuizRepository(session)
        user_repo = UserRepository(session)

        animals = await animal_repo.get_all_active()

        if not animals:
            await _edit_or_replace(
                message,
                state,
                "😔 К сожалению, животные пока не добавлены в базу. Попробуйте позже!",
                None,
            )
            return

        chosen_animal = ScoringService.choose_animal(animals, trait_scores)

        user = await user_repo.get_or_create(
            user_id=callback.from_user.id,
            first_name=callback.from_user.first_name,
            username=callback.from_user.username,
            language_code=callback.from_user.language_code,
        )

        await quiz_repo.save_result(
            user_id=user.id,
            animal_id=chosen_animal.id,
        )

    await state.update_data(
        result_animal_id=chosen_animal.id,
        result_animal_name=chosen_animal.name_ru,
        result_animal_description=chosen_animal.description,
        result_animal_code=chosen_animal.code,
        result_image_file_id=chosen_animal.image_file_id,
        result_adoption_text=chosen_animal.adoption_text,
    )

    text = build_result_text(
        animal_name=chosen_animal.name_ru,
        description=chosen_animal.description,
        adoption_text=chosen_animal.adoption_text,
    )
    keyboard = get_result_keyboard(chosen_animal.code)

    await _edit_or_replace(message, state, text, keyboard, photo_id=chosen_animal.image_file_id)


async def show_last_result(
        message: Message,
        state: FSMContext,
        user_id: int | None = None,
        callback: CallbackQuery | None = None,
) -> None:
    async with async_session_maker() as session:
        quiz_repo = QuizRepository(session)
        target_user_id = user_id if user_id is not None else message.from_user.id
        result = await quiz_repo.get_last_result(target_user_id)

    if result is None or result.animal is None:
        builder = InlineKeyboardBuilder()
        builder.row(InlineKeyboardButton(text="✅ Начать викторину", callback_data="quiz:start"))
        builder.row(InlineKeyboardButton(text="🏠 Главное меню", callback_data="menu:main"))
        no_result_text = "У тебя пока нет результатов. Пройди викторину! 🐾"
        if callback:
            await _edit_or_replace(message, state, no_result_text, builder.as_markup())
        else:
            sent = await message.answer(no_result_text, reply_markup=builder.as_markup())
            await track_bot_message(state, sent)
        return

    animal = result.animal
    text = (
        f"📋 <b>Последний результат:</b>\n\n"
        f"🎉 Твоё тотемное животное — <b>{animal.name_ru}</b>!\n\n"
        f"{animal.description}\n\n"
        f"❤️ <b>Стань опекуном:</b>\n"
        f"{animal.adoption_text}"
    )
    keyboard = get_result_keyboard(animal.code)

    if callback:
        await _edit_or_replace(message, state, text, keyboard, photo_id=animal.image_file_id)
    else:
        if animal.image_file_id:
            sent = await message.answer_photo(photo=animal.image_file_id, caption=text, reply_markup=keyboard)
        else:
            sent = await message.answer(text=text, reply_markup=keyboard)
        await track_bot_message(state, sent)


@router.callback_query(F.data == "result:gift")
async def result_gift(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()

    message = _get_callback_message(callback)
    if message is None:
        return

    try:
        await message.delete()
    except Exception:
        logger.debug("Could not delete result message before sending gift")

    sticker_choices = [
        "CAACAgIAAxkBAAIISWn2e1bNbvAQdbgtw5U7jPjU2jp2AAJBlgACmya5S0jul8hjB18XOwQ",
    ]
    sticker_id = random.choice(sticker_choices)

    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="◀️ Назад к результату", callback_data="result:last"))

    try:
        sticker_message = await message.answer_sticker(sticker=sticker_id)
        await track_bot_message(state, sticker_message)
    except Exception:
        logger.exception("Failed to send sticker, skipping")

    sent = await message.answer(
        "🎁 Твой личный подарок!\n\n"
        "Мы подготовили для тебя уникальный стикерпак "
        "с героями сегодняшней викторины.\n\n"
        "☝️ Нажми на стикер выше, чтобы добавить весь пак себе в коллекцию.",
        reply_markup=builder.as_markup(),
    )
    await track_bot_message(state, sent)


@router.callback_query(F.data == "result:last")
async def result_last(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    message = _get_callback_message(callback)
    if message is None:
        return
    await show_last_result(
        message=message,
        state=state,
        user_id=callback.from_user.id,
        callback=callback,
    )


@router.callback_query(F.data == "result:share")
async def result_share(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()

    message = _get_callback_message(callback)
    if message is None:
        return

    data = await state.get_data()
    animal_name: str = str(data.get("result_animal_name") or "")
    image_file_id: str | None = data.get("result_image_file_id")

    if not animal_name:
        async with async_session_maker() as session:
            quiz_repo = QuizRepository(session)
            result = await quiz_repo.get_last_result(callback.from_user.id)
        if result is None or result.animal is None:
            await _edit_or_replace(message, state, "Сначала пройди викторину! 🐾", None)
            return
        animal_name = result.animal.name_ru
        image_file_id = result.animal.image_file_id

    user_id = callback.from_user.id
    bot_link = f"https://t.me/SF_Zoo_Totem_Bot?start=ref_{user_id}"

    share_caption = (
        f"🐾 Моё тотемное животное — <b>{animal_name}</b>!\n\n"
        f"Я узнал это в викторине от Московского зоопарка. 🦒🐍🐯\n\n"
        f"А, какое у тебя?"
    )

    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="📤 Telegram", switch_inline_query="share"))
    builder.row(
        InlineKeyboardButton(text="🔗 VK", url=f"https://vk.com/share.php?url={quote(bot_link)}"),
        InlineKeyboardButton(
            text="💬 WhatsApp",
            url=f"https://wa.me/?text={quote(f'Моё тотемное животное — {animal_name}! Узнай своё: {bot_link}')}",
        ),
    )
    builder.row(InlineKeyboardButton(text="◀️ Назад к результату", callback_data="result:last"))

    await _edit_or_replace(message, state, share_caption, builder.as_markup(), photo_id=image_file_id)


@router.callback_query(F.data == "result:contact")
async def result_contact(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()

    message = _get_callback_message(callback)
    if message is None:
        return

    data = await state.get_data()
    animal_name = data.get("result_animal_name")

    if not animal_name:
        async with async_session_maker() as session:
            quiz_repo = QuizRepository(session)
            result = await quiz_repo.get_last_result(callback.from_user.id)
        if result is not None and result.animal is not None:
            animal_name = result.animal.name_ru
        else:
            animal_name = "неизвестно"

    user = callback.from_user
    bot = callback.bot
    if bot is None:
        return

    async with async_session_maker() as session:
        request_repo = ContactRequestRepository(session)
        await request_repo.create(
            user_id=user.id,
            animal_name=animal_name if isinstance(animal_name, str) else None,
        )

    from app.services.notification import notify_admin_contact_request
    await notify_admin_contact_request(
        bot=bot,
        user_id=user.id,
        username=user.username,
        first_name=user.first_name,
        animal_name=animal_name,
    )

    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="◀️ Назад к результату", callback_data="result:last"))

    await _edit_or_replace(
        message,
        state,
        "✅ Твой запрос отправлен! Админ свяжется с тобой в ближайшее время.\n\n"
        "Пока можешь узнать больше об опеке на сайте зоопарка:\n"
        "🔗 https://moscowzoo.ru/about/guardianship",
        builder.as_markup(),
    )


@router.callback_query(F.data == "menu:main")
async def menu_main(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    message = _get_callback_message(callback)
    if message is None:
        return
    await state.clear()

    user_from = callback.from_user

    async with async_session_maker() as session:
        user_repo = UserRepository(session)
        quiz_repo = QuizRepository(session)
        user = await user_repo.get_or_create(
            user_id=user_from.id,
            first_name=user_from.first_name,
            username=user_from.username,
            language_code=user_from.language_code,
        )
        last_result = await quiz_repo.get_last_result(user.id)

    if last_result is None:
        text = (
            f"Привет, <b>{user_from.first_name}</b>!\n\n"
            "🤔 Ты когда-нибудь задумывался, какое животное отражает твой характер?\n\n"
            "Мы подготовили для тебя тест, который определит твоё тотемное животное"
            " среди обитателей Московского зоопарка.\n\n"
            "🎁 В конце — персональный результат и подарок!\n\n"
            "Поехали? 🚀"
        )
    else:
        text = (
            f"С возвращением, <b>{user_from.first_name}</b>! 🐾\n\n"
            "Рады снова тебя видеть в викторине.\n\n"
            "Хочешь пройти тест ещё раз или посмотреть свой прошлый результат?"
        )

    keyboard = get_start_keyboard(has_previous_result=(last_result is not None))
    await _edit_or_replace(message, state, text, keyboard)


@router.callback_query(F.data == "result:share_from_menu")
async def result_share_from_menu(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()

    message = _get_callback_message(callback)
    if message is None:
        return

    data = await state.get_data()
    animal_name: str = str(data.get("result_animal_name") or "")
    image_file_id: str | None = data.get("result_image_file_id")

    if not animal_name:
        async with async_session_maker() as session:
            quiz_repo = QuizRepository(session)
            result = await quiz_repo.get_last_result(callback.from_user.id)
        if result is None or result.animal is None:
            await _edit_or_replace(message, state, "Сначала пройди викторину! 🐾", None)
            return
        animal_name = result.animal.name_ru
        image_file_id = result.animal.image_file_id

    user_id = callback.from_user.id
    bot_link = f"https://t.me/SF_Zoo_Totem_Bot?start=ref_{user_id}"

    share_caption = (
        f"🐾 Моё тотемное животное — <b>{animal_name}</b>!\n\n"
        f"Я узнал это в викторине от Московского зоопарка. 🦒🐍🐯\n\n"
        f"А, какое у тебя?"
    )

    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="📤 Telegram", switch_inline_query="share"))
    builder.row(
        InlineKeyboardButton(text="🔗 VK", url=f"https://vk.com/share.php?url={quote(bot_link)}"),
        InlineKeyboardButton(
            text="💬 WhatsApp",
            url=f"https://wa.me/?text={quote(f'Моё тотемное животное — {animal_name}! \n\n'
                                             f'Узнай своё: {bot_link}')}",
        ),
    )
    builder.row(InlineKeyboardButton(text="🏠 Главное меню", callback_data="menu:main"))

    await _edit_or_replace(message, state, share_caption, builder.as_markup(), photo_id=image_file_id)
