import logging

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
    PhotoSize,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.config import settings
from app.database.connection import async_session_maker
from app.database.repositories.animal_repo import AnimalRepository
from app.database.repositories.contact_request_repo import ContactRequestRepository
from app.database.repositories.feedback_repo import FeedbackRepository
from app.database.repositories.quiz_repo import QuizRepository
from app.database.repositories.user_repo import UserRepository
from app.services.command_ui import send_replacing_last_bot_message, track_bot_message
from app.states.quiz_states import AdminStates

logger = logging.getLogger(__name__)

router = Router()

ALL_TRAITS: dict[str, str] = {
    "calm": "Спокойствие",
    "social": "Общительность",
    "leader": "Лидерство",
    "solo": "Независимость",
    "active": "Активность",
    "intellect": "Интеллект",
    "care": "Забота",
    "comfort": "Уют",
    "nature": "Природа",
    "foodie": "Гурман",
    "unique": "Уникальность",
    "observer": "Наблюдательность",
    "playful": "Игривость",
    "strong": "Сила",
    "grace": "Грация",
    "mystery": "Загадочность",
    "loyalty": "Верность",
    "resilience": "Выносливость",
}


def is_admin(message: Message | CallbackQuery) -> bool:
    user_id = (
        message.from_user.id
        if isinstance(message, Message)
        else message.from_user.id
    )
    return user_id == settings.ADMIN_ID


def get_admin_menu_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="📊 Статистика", callback_data="admin:stats")
    )
    builder.row(
        InlineKeyboardButton(text="+ Добавить животное", callback_data="admin:add_animal"),
        InlineKeyboardButton(text="✏️ Редактировать", callback_data="admin:edit_animal"),
    )
    builder.row(
        InlineKeyboardButton(text="💬 Отзывы", callback_data="admin:feedbacks"),
    )
    builder.row(
        InlineKeyboardButton(text="🧑‍🔬 Заявки к админу", callback_data="admin:contact_requests"),
    )
    builder.row(
        InlineKeyboardButton(text="🏠 Главное меню", callback_data="menu:main"),
    )
    return builder.as_markup()


async def _safe_edit_callback(callback: CallbackQuery, state: FSMContext, text: str, keyboard):
    return await send_replacing_last_bot_message(
        callback.message,
        state,
        text=text,
        reply_markup=keyboard,
    )


@router.message(Command("admin"))
async def cmd_admin(message: Message, state: FSMContext) -> None:
    if not is_admin(message):
        await send_replacing_last_bot_message(
            message,
            state,
            text="⛔ У вас нет доступа к этой команде.",
        )
        return

    await send_replacing_last_bot_message(
        message,
        state,
        text=(
            "👋 <b>Панель администратора</b>\n\n"
            "Выберите действие:"
        ),
        reply_markup=get_admin_menu_keyboard(),
    )


@router.callback_query(F.data == "admin:stats")
async def admin_stats(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(callback):
        await callback.answer("⛔ Нет доступа.", show_alert=True)
        return

    await callback.answer()

    async with async_session_maker() as session:
        user_repo = UserRepository(session)
        quiz_repo = QuizRepository(session)
        animal_repo = AnimalRepository(session)

        all_users = await user_repo.get_all()
        all_results = await quiz_repo.get_all_results()
        top_animals = await quiz_repo.get_top_animals(limit=3)
        all_animals = await animal_repo.get_all()

    total_users = len(all_users)
    total_results = len(all_results)

    top_text = ""
    for i, (animal_id, count) in enumerate(top_animals, start=1):
        animal = next((a for a in all_animals if a.id == animal_id), None)
        name = animal.name_ru if animal else f"ID {animal_id}"
        top_text += f"{i}. {name} — {count} раз\n"

    text = (
        "📊 <b>Статистика бота</b>\n\n"
        f"👥 Всего пользователей: <b>{total_users}</b>\n\n"
        f"✅ Всего пройденных тестов: <b>{total_results}</b>\n\n"
        f"🏆 Топ-3 тотемных животных:\n"
        f"<b>{top_text or 'Данных пока нет.'}</b>"
    )

    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="◀️ Назад", callback_data="admin:menu")
    )

    await _safe_edit_callback(callback, state, text, builder.as_markup())


def get_traits_keyboard(selected: list[str]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    for code, name_ru in ALL_TRAITS.items():
        mark = "✅" if code in selected else "◻️"
        builder.row(
            InlineKeyboardButton(
                text=f"{mark} {code} ({name_ru})",
                callback_data=f"admin:trait:{code}",
            )
        )

    builder.row(
        InlineKeyboardButton(
            text="✓ Подтвердить выбор",
            callback_data="admin:traits_done",
        )
    )

    builder.row(
        InlineKeyboardButton(
            text="❌ Отменить добавление",
            callback_data="admin:add_cancel",
        )
    )

    return builder.as_markup()


def get_cancel_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="❌ Отменить добавление",
            callback_data="admin:add_cancel",
        )
    )
    return builder.as_markup()


@router.callback_query(F.data == "admin:add_cancel")
async def admin_add_cancel(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(callback):
        await callback.answer("⛔ Нет доступа.", show_alert=True)
        return
    await callback.answer()
    await state.clear()
    await _safe_edit_callback(
        callback,
        state,
        "❌ Добавление животного отменено.",
        get_admin_menu_keyboard(),
    )


@router.callback_query(F.data == "admin:add_animal")
async def admin_add_animal_start(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(callback):
        await callback.answer("⛔ Нет доступа.", show_alert=True)
        return
    await callback.answer()
    await state.set_state(AdminStates.waiting_animal_code)
    text = (
        "+ <b>Добавление нового животного</b>\n\n"
        "Шаг 1/6: \n\n"
        "❓ Введите уникальный код животного на латинице.\n\n"
        "<i>Код используется системой для идентификации животного "
        "в базе данных. Пользователи его не видят.</i>\n\n"
        "<i>💡 Пример: capybara</i>"
    )
    sent = await _safe_edit_callback(callback, state, text, get_cancel_keyboard())
    try:
        await state.update_data(selected_traits=[], prompt_message_id=getattr(sent, "message_id", None))
    except Exception:
        await state.update_data(selected_traits=[], prompt_message_id=None)


@router.message(AdminStates.waiting_animal_code)
async def admin_receive_code(message: Message, state: FSMContext) -> None:
    if not is_admin(message):
        return
    code = message.text.strip().lower()
    if not code.replace("_", "").isalpha():
        sent = await message.answer(
            "❌ Код должен содержать только латинские буквы и знак подчёркивания.\n"
            "Попробуйте ещё раз:",
            reply_markup=get_cancel_keyboard(),
        )
        await track_bot_message(state, sent)
        return
    async with async_session_maker() as session:
        animal_repo = AnimalRepository(session)
        existing = await animal_repo.get_by_code(code)
    if existing:
        sent = await message.answer(
            f"❌ Животное с кодом <code>{code}</code> уже существует.\n"
            "Введите другой код:",
            reply_markup=get_cancel_keyboard(),
        )
        await track_bot_message(state, sent)
        return
    await state.update_data(animal_code=code)
    await state.set_state(AdminStates.waiting_animal_name)
    try:
        await message.delete()
    except Exception:
        pass

    data = await state.get_data()
    prompt_id = data.get("prompt_message_id")
    text = (
        f"✅ Код: <code>{code}</code>\n\n"
        "Шаг 2/6: \n\n"
        "❓ Введите название животного на русском языке.\n\n"
        "<i>💡 Пример: Капибара</i>"
    )
    if prompt_id:
        try:
            await message.bot.edit_message_text(chat_id=message.chat.id, message_id=prompt_id, text=text, reply_markup=get_cancel_keyboard())
        except Exception:
            sent = await message.answer(text, reply_markup=get_cancel_keyboard())
            await track_bot_message(state, sent)
    else:
        sent = await message.answer(text, reply_markup=get_cancel_keyboard())
        await track_bot_message(state, sent)


@router.message(AdminStates.waiting_animal_name)
async def admin_receive_name(message: Message, state: FSMContext) -> None:
    if not is_admin(message):
        return
    name = message.text.strip()
    await state.update_data(animal_name=name)
    await state.set_state(AdminStates.waiting_animal_description)

    try:
        await message.delete()
    except Exception:
        pass

    data = await state.get_data()
    prompt_id = data.get("prompt_message_id")
    text = (
        f"✅ Название: <b>{name}</b>\n\n"
        "Шаг 3/6: \n\n"
        "❓ Введите описание животного.\n\n"
        "<i>💡 Это текст, который увидит пользователь в результате викторины.</i>"
    )
    if prompt_id:
        try:
            await message.bot.edit_message_text(chat_id=message.chat.id, message_id=prompt_id, text=text, reply_markup=get_cancel_keyboard())
        except Exception:
            sent = await message.answer(text, reply_markup=get_cancel_keyboard())
            await track_bot_message(state, sent)
    else:
        sent = await message.answer(text, reply_markup=get_cancel_keyboard())
        await track_bot_message(state, sent)


@router.message(AdminStates.waiting_animal_description)
async def admin_receive_description(message: Message, state: FSMContext) -> None:
    if not is_admin(message):
        return
    description = message.text.strip()
    await state.update_data(animal_description=description)
    await state.set_state(AdminStates.waiting_animal_adoption_text)

    try:
        await message.delete()
    except Exception:
        pass

    data = await state.get_data()
    prompt_id = data.get("prompt_message_id")
    text = (
        "✅ Описание сохранено.\n\n"
        "Шаг 4/6: \n\n"
        "❓ Введите текст призыва к опеке.\n\n"
        "<i>💡 Пример: Стань опекуном капибары! "
        "Твоя помощь обеспечит ей свежие арбузы и тыквы, "
        "чтобы она и дальше дарила нам уроки спокойствия. 🍉</i>"
    )
    if prompt_id:
        try:
            await message.bot.edit_message_text(chat_id=message.chat.id, message_id=prompt_id, text=text, reply_markup=get_cancel_keyboard())
        except Exception:
            sent = await message.answer(text, reply_markup=get_cancel_keyboard())
            await track_bot_message(state, sent)
    else:
        sent = await message.answer(text, reply_markup=get_cancel_keyboard())
        await track_bot_message(state, sent)


@router.message(AdminStates.waiting_animal_adoption_text)
async def admin_receive_adoption_text(message: Message, state: FSMContext) -> None:
    if not is_admin(message):
        return
    adoption_text = message.text.strip()
    await state.update_data(animal_adoption_text=adoption_text)
    await state.set_state(AdminStates.waiting_animal_traits)
    data = await state.get_data()
    selected = data.get("selected_traits", [])

    try:
        await message.delete()
    except Exception:
        pass

    sent = await message.answer(
        "✅ Текст опеки сохранён.\n\n"
        "Шаг 5/6: \n\n"
        "❓ Выберите теги животного (от 4 до 6).\n\n"
        "<i>💡 Нажимайте на теги для выбора, затем нажмите «✓ Подтвердить».</i>",
        reply_markup=get_traits_keyboard(selected),
    )
    await track_bot_message(state, sent)


@router.callback_query(AdminStates.waiting_animal_traits, F.data.startswith("admin:trait:"))
async def admin_toggle_trait(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(callback):
        await callback.answer("⛔ Нет доступа.", show_alert=True)
        return
    trait = callback.data.split(":")[2]
    data = await state.get_data()
    selected: list[str] = data.get("selected_traits", [])
    if trait in selected:
        selected.remove(trait)
    else:
        selected.append(trait)
    await state.update_data(selected_traits=selected)
    await callback.message.edit_reply_markup(
        reply_markup=get_traits_keyboard(selected),
    )
    await callback.answer(f"{'✅ Добавлен' if trait in selected else '❌ Убран'}: {trait}")


@router.callback_query(AdminStates.waiting_animal_traits, F.data == "admin:traits_done")
async def admin_traits_done(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(callback):
        await callback.answer("⛔ Нет доступа.", show_alert=True)
        return
    data = await state.get_data()
    selected = data.get("selected_traits", [])
    if len(selected) < 4:
        await callback.answer(
            f"⚠️ Выберите минимум 4 тега! Сейчас выбрано: {len(selected)}",
            show_alert=True,
        )
        return
    if len(selected) > 6:
        await callback.answer(
            f"⚠️ Максимум 6 тегов! Сейчас выбрано: {len(selected)}",
            show_alert=True,
        )
        return
    await callback.answer()
    await state.set_state(AdminStates.waiting_animal_photo)
    data = await state.get_data()
    prompt_id = data.get("prompt_message_id")
    text = (
        f"✅ Теги выбраны: <code>{', '.join(selected)}</code>\n\n"
        "Шаг 6/6: \n\n"
        "❓ Отправьте фото животного.\n\n"
        "<i>💡 Используйте реалистичное фото хорошего качества.</i>"
    )
    if prompt_id:
        try:
            await callback.message.bot.edit_message_text(chat_id=callback.message.chat.id, message_id=prompt_id, text=text, reply_markup=get_cancel_keyboard())
        except Exception:
            sent = await _safe_edit_callback(callback, state, text, get_cancel_keyboard())
            if sent is not None:
                await state.update_data(prompt_message_id=getattr(sent, "message_id", None))
    else:
        sent = await _safe_edit_callback(callback, state, text, get_cancel_keyboard())
        if sent is not None:
            await state.update_data(prompt_message_id=getattr(sent, "message_id", None))


@router.message(AdminStates.waiting_animal_photo, F.photo)
async def admin_receive_photo(message: Message, state: FSMContext) -> None:
    if not is_admin(message):
        return

    photo: PhotoSize = message.photo[-1]
    file_id = photo.file_id

    data = await state.get_data()

    async with async_session_maker() as session:
        animal_repo = AnimalRepository(session)
        animal = await animal_repo.create(
            code=data["animal_code"],
            name_ru=data["animal_name"],
            description=data["animal_description"],
            adoption_text=data["animal_adoption_text"],
            image_file_id=file_id,
            trait_codes=data["selected_traits"],
        )

    try:
        await message.delete()
    except Exception:
        pass

    prompt_id = data.get("prompt_message_id")
    text = (
        f"🎉 <b>Животное успешно добавлено!</b>\n\n"
        f"📝 Название: <b>{animal.name_ru}</b>\n\n"
        f"🔑 Код: <code>{animal.code}</code>\n\n"
        f"🏷 Теги: <code>{', '.join(data['selected_traits'])}</code>"
    )
    await state.clear()
    if prompt_id:
        try:
            await message.bot.edit_message_text(chat_id=message.chat.id, message_id=prompt_id, text=text, reply_markup=get_admin_menu_keyboard())
        except Exception:
            sent = await message.answer(text, reply_markup=get_admin_menu_keyboard())
            await track_bot_message(state, sent)
    else:
        sent = await message.answer(text, reply_markup=get_admin_menu_keyboard())
        await track_bot_message(state, sent)


@router.message(AdminStates.waiting_animal_photo)
async def admin_photo_wrong_format(message: Message, state: FSMContext) -> None:
    sent = await message.answer(
        "❌ Пожалуйста, отправьте именно фотографию, а не файл или текст."
    )
    await track_bot_message(state, sent)


@router.callback_query(F.data == "admin:edit_animal")
async def admin_edit_animal_start(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(callback):
        await callback.answer("⛔ Нет доступа.", show_alert=True)
        return

    await callback.answer()

    async with async_session_maker() as session:
        animal_repo = AnimalRepository(session)
        animals = await animal_repo.get_all()

    if not animals:
        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(text="◀️ Назад", callback_data="admin:menu")
        )
        await _safe_edit_callback(callback, state, "Животных пока нет в базе.", builder.as_markup())
        return

    builder = InlineKeyboardBuilder()
    for animal in animals:
        status = "✅" if animal.is_active else "❌"
        builder.row(
            InlineKeyboardButton(
                text=f"{status} {animal.name_ru}",
                callback_data=f"admin:edit:{animal.id}",
            )
        )
    builder.row(
        InlineKeyboardButton(text="◀️ Назад", callback_data="admin:menu")
    )

    await state.set_state(AdminStates.choosing_animal_to_edit)
    await _safe_edit_callback(
        callback,
        state,
        "✏️ <b>Редактирование животного</b>\n\nВыберите животное:",
        builder.as_markup(),
    )


@router.callback_query(AdminStates.choosing_animal_to_edit, F.data.startswith("admin:edit:"))
async def admin_choose_edit_field(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(callback):
        await callback.answer("⛔ Нет доступа.", show_alert=True)
        return

    animal_id = int(callback.data.split(":")[2])
    await state.update_data(editing_animal_id=animal_id)
    await state.set_state(AdminStates.choosing_edit_field)

    async with async_session_maker() as session:
        animal_repo = AnimalRepository(session)
        animal = await animal_repo.get_by_id(animal_id)

    await state.update_data(
        editing_animal_id=animal_id,
        editing_animal_name=animal.name_ru if animal else None,
    )
    await state.set_state(AdminStates.choosing_edit_field)

    await callback.answer()

    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="📸 Фото", callback_data="admin:edit_field:photo"),
        InlineKeyboardButton(text="📝 Название", callback_data="admin:edit_field:name"),
    )
    builder.row(
        InlineKeyboardButton(text="📄 Описание", callback_data="admin:edit_field:description"),
        InlineKeyboardButton(text="❤️ Текст опеки", callback_data="admin:edit_field:adoption"),
    )
    builder.row(
        InlineKeyboardButton(text="🏷 Теги", callback_data="admin:edit_field:traits"),
    )
    builder.row(
        InlineKeyboardButton(text="❌ Деактивировать", callback_data="admin:edit_field:deactivate"),
        InlineKeyboardButton(text="✅ Активировать", callback_data="admin:edit_field:activate"),
    )
    builder.row(
        InlineKeyboardButton(text="🗑 Удалить", callback_data="admin:edit_field:delete"),
    )
    builder.row(
        InlineKeyboardButton(text="◀️ Назад", callback_data="admin:edit_animal")
    )

    status = "✅ активно" if animal.is_active else "❌ деактивировано"
    await _safe_edit_callback(
        callback,
        state,
        f"✏️ Редактирование: <b>{animal.name_ru}</b> ({status})\n\nЧто изменить?",
        builder.as_markup(),
    )


@router.callback_query(AdminStates.choosing_edit_field, F.data.startswith("admin:edit_field:"))
async def admin_edit_field(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(callback):
        await callback.answer("⛔ Нет доступа.", show_alert=True)
        return

    field = callback.data.split(":")[2]
    await callback.answer()

    if field == "photo":
        data = await state.get_data()
        animal_name = data.get("editing_animal_name") or "выбранного животного"
        await state.set_state(AdminStates.waiting_new_photo)
        await _safe_edit_callback(
            callback,
            state,
            f'📸 Отправьте новое фото для "{animal_name}":',
            None,
        )

    elif field == "name":
        await state.set_state(AdminStates.waiting_new_name)
        await _safe_edit_callback(callback, state, "📝 Введите новое название:", None)

    elif field == "description":
        await state.set_state(AdminStates.waiting_new_description)
        await _safe_edit_callback(callback, state, "📄 Введите новое описание:", None)

    elif field == "adoption":
        await state.set_state(AdminStates.waiting_new_adoption_text)
        await _safe_edit_callback(callback, state, "❤️ Введите новый текст опеки:", None)

    elif field == "deactivate":
        data = await state.get_data()
        animal_id = data.get("editing_animal_id")
        if animal_id is None:
            await callback.answer("❌ Животное не выбрано.", show_alert=True)
            return

        async with async_session_maker() as session:
            animal_repo = AnimalRepository(session)
            animal = await animal_repo.get_by_id(animal_id)
            if not animal:
                await _safe_edit_callback(callback, state, "❌ Животное не найдено.", get_admin_menu_keyboard())
                return
            await animal_repo.deactivate(animal)

        await state.clear()
        await _safe_edit_callback(
            callback,
            state,
            f"✅ Животное <b>{animal.name_ru}</b> деактивировано.",
            get_admin_menu_keyboard(),
        )

    elif field == "activate":
        data = await state.get_data()
        animal_id = data.get("editing_animal_id")
        if animal_id is None:
            await callback.answer("❌ Животное не выбрано.", show_alert=True)
            return

        async with async_session_maker() as session:
            animal_repo = AnimalRepository(session)
            animal = await animal_repo.get_by_id(animal_id)
            if not animal:
                await _safe_edit_callback(callback, state, "❌ Животное не найдено.", get_admin_menu_keyboard())
                return
            await animal_repo.activate(animal)

        await state.clear()
        await _safe_edit_callback(
            callback,
            state,
            f"✅ Животное <b>{animal.name_ru}</b> активировано.",
            get_admin_menu_keyboard(),
        )

    elif field == "traits":
        data = await state.get_data()
        animal_id = data.get("editing_animal_id")

        async with async_session_maker() as session:
            animal_repo = AnimalRepository(session)
            animal = await animal_repo.get_by_id(animal_id)

        current_traits = [rel.trait_code for rel in animal.traits]
        await state.update_data(selected_traits=current_traits)
        await state.set_state(AdminStates.waiting_edit_traits)

        await _safe_edit_callback(
            callback,
            state,
            f"🏷 Текущие теги: <code>{', '.join(current_traits)}</code>\n\n"
            "Нажимайте на теги чтобы добавить или убрать, затем нажмите «✓ Подтвердить».",
            get_traits_keyboard(current_traits),
        )

    elif field == "delete":
        data = await state.get_data()
        animal_id = data.get("editing_animal_id")

        async with async_session_maker() as session:
            animal_repo = AnimalRepository(session)
            animal = await animal_repo.get_by_id(animal_id)

        await state.set_state(AdminStates.confirm_delete)

        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(
                text="🗑 Да, удалить",
                callback_data=f"admin:confirm_delete:{animal_id}",
            )
        )
        builder.row(
            InlineKeyboardButton(
                text="◀️ Отмена",
                callback_data="admin:edit_animal",
            )
        )

        await _safe_edit_callback(
            callback,
            state,
            f"⚠️ <b>Удаление животного</b>\n\n"
            f"Вы уверены что хотите полностью удалить <b>{animal.name_ru}</b>?\n\n="
            f"История результатов викторины сохранится, "
            f"но связь с этим животным будет потеряна.",
            builder.as_markup(),
        )


@router.callback_query(AdminStates.waiting_edit_traits, F.data.startswith("admin:trait:"))
async def admin_toggle_edit_trait(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(callback):
        await callback.answer("⛔ Нет доступа.", show_alert=True)
        return

    trait = callback.data.split(":")[2]
    data = await state.get_data()
    selected: list[str] = data.get("selected_traits", [])

    if trait in selected:
        selected.remove(trait)
    else:
        selected.append(trait)

    await state.update_data(selected_traits=selected)
    await callback.message.edit_reply_markup(
        reply_markup=get_traits_keyboard(selected),
    )
    await callback.answer(f"{'✅ Добавлен' if trait in selected else '❌ Убран'}: {trait}")


@router.callback_query(AdminStates.waiting_edit_traits, F.data == "admin:traits_done")
async def admin_edit_traits_done(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(callback):
        await callback.answer("⛔ Нет доступа.", show_alert=True)
        return

    data = await state.get_data()
    selected: list[str] = data.get("selected_traits", [])

    if len(selected) < 4:
        await callback.answer(
            f"⚠️ Выберите минимум 4 тега! Сейчас выбрано: {len(selected)}",
            show_alert=True,
        )
        return

    if len(selected) > 6:
        await callback.answer(
            f"⚠️ Максимум 6 тегов! Сейчас выбрано: {len(selected)}",
            show_alert=True,
        )
        return

    animal_id = data.get("editing_animal_id")

    async with async_session_maker() as session:
        animal_repo = AnimalRepository(session)
        animal = await animal_repo.get_by_id(animal_id)
        await animal_repo.update_traits(animal, selected)

    await callback.answer()
    data = await state.get_data()
    prompt_id = data.get("prompt_message_id")
    await state.clear()
    text = (
        f"✅ Теги для <b>{animal.name_ru}</b> обновлены!\n\n"
        f"Новые теги: <code>{', '.join(selected)}</code>"
    )
    if prompt_id:
        try:
            await callback.message.bot.edit_message_text(chat_id=callback.message.chat.id, message_id=prompt_id, text=text, reply_markup=get_admin_menu_keyboard())
        except Exception:
            await _safe_edit_callback(callback, state, text, get_admin_menu_keyboard())
    else:
        await _safe_edit_callback(callback, state, text, get_admin_menu_keyboard())


@router.callback_query(AdminStates.confirm_delete, F.data.startswith("admin:confirm_delete:"))
async def admin_confirm_delete(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(callback):
        await callback.answer("⛔ Нет доступа.", show_alert=True)
        return

    animal_id = int(callback.data.split(":")[2])
    await callback.answer()

    async with async_session_maker() as session:
        animal_repo = AnimalRepository(session)
        animal = await animal_repo.get_by_id(animal_id)
        name = animal.name_ru
        await animal_repo.delete(animal)

    data = await state.get_data()
    prompt_id = data.get("prompt_message_id")
    await state.clear()
    text = f"🗑 Животное <b>{name}</b> удалено."
    if prompt_id:
        try:
            await callback.message.bot.edit_message_text(chat_id=callback.message.chat.id, message_id=prompt_id, text=text, reply_markup=get_admin_menu_keyboard())
        except Exception:
            await _safe_edit_callback(callback, state, text, get_admin_menu_keyboard())
    else:
        await _safe_edit_callback(callback, state, text, get_admin_menu_keyboard())


@router.message(AdminStates.waiting_new_photo, F.photo)
async def admin_update_photo(message: Message, state: FSMContext) -> None:
    if not is_admin(message):
        return

    data = await state.get_data()
    animal_id = data.get("editing_animal_id")
    file_id = message.photo[-1].file_id

    async with async_session_maker() as session:
        animal_repo = AnimalRepository(session)
        animal = await animal_repo.get_by_id(animal_id)
        await animal_repo.update_image(animal, file_id)

    data = await state.get_data()
    prompt_id = data.get("prompt_message_id")
    await state.clear()
    text = f"✅ Фото для <b>{animal.name_ru}</b> обновлено!"
    if prompt_id:
        try:
            await message.bot.edit_message_text(chat_id=message.chat.id, message_id=prompt_id, text=text, reply_markup=get_admin_menu_keyboard())
            return
        except Exception:
            pass

    sent = await message.answer(text, reply_markup=get_admin_menu_keyboard())
    await track_bot_message(state, sent)


@router.message(AdminStates.waiting_new_name)
async def admin_update_name(message: Message, state: FSMContext) -> None:
    if not is_admin(message):
        return

    data = await state.get_data()
    animal_id = data.get("editing_animal_id")
    new_name = message.text.strip()

    async with async_session_maker() as session:
        animal_repo = AnimalRepository(session)
        animal = await animal_repo.get_by_id(animal_id)
        await animal_repo.update_name(animal, new_name)

    data = await state.get_data()
    prompt_id = data.get("prompt_message_id")
    await state.clear()
    text = f"✅ Название обновлено: <b>{new_name}</b>"
    if prompt_id:
        try:
            await message.bot.edit_message_text(chat_id=message.chat.id, message_id=prompt_id, text=text, reply_markup=get_admin_menu_keyboard())
            return
        except Exception:
            pass
    sent = await message.answer(text, reply_markup=get_admin_menu_keyboard())
    await track_bot_message(state, sent)


@router.message(AdminStates.waiting_new_description)
async def admin_update_description(message: Message, state: FSMContext) -> None:
    if not is_admin(message):
        return

    data = await state.get_data()
    animal_id = data.get("editing_animal_id")
    new_description = message.text.strip()

    async with async_session_maker() as session:
        animal_repo = AnimalRepository(session)
        animal = await animal_repo.get_by_id(animal_id)
        await animal_repo.update_description(animal, new_description)

    data = await state.get_data()
    prompt_id = data.get("prompt_message_id")
    await state.clear()
    text = "✅ Описание обновлено!"
    if prompt_id:
        try:
            await message.bot.edit_message_text(chat_id=message.chat.id, message_id=prompt_id, text=text, reply_markup=get_admin_menu_keyboard())
            return
        except Exception:
            pass
    sent = await message.answer(text, reply_markup=get_admin_menu_keyboard())
    await track_bot_message(state, sent)


@router.message(AdminStates.waiting_new_adoption_text)
async def admin_update_adoption_text(message: Message, state: FSMContext) -> None:
    if not is_admin(message):
        return

    data = await state.get_data()
    animal_id = data.get("editing_animal_id")
    new_adoption_text = message.text.strip()

    async with async_session_maker() as session:
        animal_repo = AnimalRepository(session)
        animal = await animal_repo.get_by_id(animal_id)
        await animal_repo.update_adoption_text(animal, new_adoption_text)

    data = await state.get_data()
    prompt_id = data.get("prompt_message_id")
    await state.clear()
    text = "✅ Текст опеки обновлён!"
    if prompt_id:
        try:
            await message.bot.edit_message_text(chat_id=message.chat.id, message_id=prompt_id, text=text, reply_markup=get_admin_menu_keyboard())
            return
        except Exception:
            pass
    sent = await message.answer(text, reply_markup=get_admin_menu_keyboard())
    await track_bot_message(state, sent)


@router.callback_query(F.data == "admin:feedbacks")
async def admin_feedbacks(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(callback):
        await callback.answer("⛔ Нет доступа.", show_alert=True)
        return

    await callback.answer()

    async with async_session_maker() as session:
        feedback_repo = FeedbackRepository(session)
        feedbacks = await feedback_repo.get_new()

    if not feedbacks:
        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(text="◀️ Назад", callback_data="admin:menu")
        )
        await _safe_edit_callback(callback, state, "💬 Новых отзывов нет.", builder.as_markup())
        return

    builder = InlineKeyboardBuilder()
    for fb in feedbacks:
        preview = fb.message[:30] + "..." if len(fb.message) > 30 else fb.message
        builder.row(
            InlineKeyboardButton(
                text=f"#{fb.id} — {preview}",
                callback_data=f"admin:feedback:{fb.id}",
            )
        )
    builder.row(
        InlineKeyboardButton(text="◀️ Назад", callback_data="admin:menu")
    )

    await _safe_edit_callback(callback, state, f"💬 <b>Новые отзывы ({len(feedbacks)}):</b>", builder.as_markup())


@router.callback_query(F.data == "admin:contact_requests")
async def admin_contact_requests(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(callback):
        await callback.answer("⛔ Нет доступа.", show_alert=True)
        return

    await callback.answer()

    async with async_session_maker() as session:
        request_repo = ContactRequestRepository(session)
        requests = await request_repo.get_new()

    if not requests:
        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(text="◀️ Назад", callback_data="admin:menu")
        )
        await _safe_edit_callback(callback, state, "🧑‍🔬 Новых заявок к админу нет.", builder.as_markup())
        return

    builder = InlineKeyboardBuilder()
    for req in requests:
        animal = req.animal_name or "без животного"
        preview = animal[:28] + "..." if len(animal) > 28 else animal
        builder.row(
            InlineKeyboardButton(
                text=f"#{req.id} — {preview}",
                callback_data=f"admin:contact_request:{req.id}",
            )
        )
    builder.row(
        InlineKeyboardButton(text="◀️ Назад", callback_data="admin:menu")
    )

    await _safe_edit_callback(callback, state, f"🧑‍🔬 <b>Новые заявки к админу ({len(requests)}):</b>", builder.as_markup())


@router.callback_query(F.data.startswith("admin:contact_request:"))
async def admin_view_contact_request(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(callback):
        await callback.answer("⛔ Нет доступа.", show_alert=True)
        return

    request_id = int(callback.data.split(":")[2])
    await callback.answer()

    async with async_session_maker() as session:
        request_repo = ContactRequestRepository(session)
        request = await request_repo.get_by_id(request_id)
        user_repo = UserRepository(session)
        user = await user_repo.get_by_id(request.user_id)

    if not request:
        await _safe_edit_callback(callback, state, "Заявка не найдена.", get_admin_menu_keyboard())
        return

    user_mention = f"@{user.username}" if user and user.username else f"ID: {request.user_id}"

    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="✅ Обработана",
            callback_data=f"admin:contact_request_resolve:{request_id}",
        )
    )
    builder.row(
        InlineKeyboardButton(text="◀️ К списку", callback_data="admin:contact_requests")
    )

    await _safe_edit_callback(
        callback,
        state,
        f"🧑‍🔬 <b>Заявка #{request.id}</b>\n\n"
        f"👤 От: {user_mention} (ID: <code>{request.user_id}</code>)\n"
        f"🐾 Тотемное животное: <b>{request.animal_name or 'не указано'}</b>\n"
        f"📅 {request.created_at.strftime('%d.%m.%Y %H:%M')}",
        builder.as_markup(),
    )


@router.callback_query(F.data.startswith("admin:contact_request_resolve:"))
async def admin_resolve_contact_request(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(callback):
        await callback.answer("⛔ Нет доступа.", show_alert=True)
        return

    request_id = int(callback.data.split(":")[2])
    await callback.answer()

    async with async_session_maker() as session:
        request_repo = ContactRequestRepository(session)
        request = await request_repo.get_by_id(request_id)
        if not request:
            await _safe_edit_callback(callback, state, "Заявка не найдена.", get_admin_menu_keyboard())
            return
        await request_repo.update_status(request, "RESOLVED")

    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="◀️ К списку заявок", callback_data="admin:contact_requests")
    )
    builder.row(
        InlineKeyboardButton(text="🔧 Меню админа", callback_data="admin:menu")
    )

    await _safe_edit_callback(
        callback,
        state,
        f"✅ Заявка #{request_id} отмечена как обработанная.",
        builder.as_markup(),
    )


@router.callback_query(F.data.startswith("admin:feedback:"))
async def admin_view_feedback(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(callback):
        await callback.answer("⛔ Нет доступа.", show_alert=True)
        return

    feedback_id = int(callback.data.split(":")[2])
    await callback.answer()

    async with async_session_maker() as session:
        feedback_repo = FeedbackRepository(session)
        feedback = await feedback_repo.get_by_id(feedback_id)
        user_repo = UserRepository(session)
        user = await user_repo.get_by_id(feedback.user_id)

    if not feedback:
        await _safe_edit_callback(callback, state, "Отзыв не найден.", get_admin_menu_keyboard())
        return

    user_mention = f"@{user.username}" if user and user.username else f"ID: {feedback.user_id}"

    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="✅ Обработан",
            callback_data=f"admin:feedback_resolve:{feedback_id}",
        )
    )
    builder.row(
        InlineKeyboardButton(text="◀️ К списку", callback_data="admin:feedbacks")
    )

    await _safe_edit_callback(
        callback,
        state,
        f"💬 <b>Отзыв #{feedback.id}</b>\n\n"
        f"👤 От: {user_mention} (ID: <code>{feedback.user_id}</code>)\n"
        f"📅 {feedback.created_at.strftime('%d.%m.%Y %H:%M')}\n\n"
        f"📝 {feedback.message}",
        builder.as_markup(),
    )


@router.callback_query(F.data.startswith("admin:feedback_resolve:"))
async def admin_resolve_feedback(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(callback):
        await callback.answer("⛔ Нет доступа.", show_alert=True)
        return

    feedback_id = int(callback.data.split(":")[2])
    await callback.answer()

    async with async_session_maker() as session:
        feedback_repo = FeedbackRepository(session)
        feedback = await feedback_repo.get_by_id(feedback_id)
        await feedback_repo.update_status(feedback, "RESOLVED")

    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="◀️ К списку отзывов", callback_data="admin:feedbacks")
    )
    builder.row(
        InlineKeyboardButton(text="🔧 Меню админа", callback_data="admin:menu")
    )

    await _safe_edit_callback(
        callback,
        state,
        f"✅ Отзыв #{feedback_id} отмечен как обработанный.",
        builder.as_markup(),
    )


@router.callback_query(F.data == "admin:menu")
async def admin_menu(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(callback):
        await callback.answer("⛔ Нет доступа.", show_alert=True)
        return

    await callback.answer()
    await state.clear()

    await _safe_edit_callback(
        callback,
        state,
        "👋 <b>Панель администратора</b>\n\n"
        "Выберите действие:",
        get_admin_menu_keyboard(),
    )
