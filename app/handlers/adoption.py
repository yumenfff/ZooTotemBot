import logging

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardButton, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.services.command_ui import send_replacing_last_bot_message

logger = logging.getLogger(__name__)

router = Router()


def get_adoption_keyboard(from_result: bool = False):
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="🌐 Оформить опеку на сайте",
            url="https://moscowzoo.ru/about/guardianship",
        )
    )
    if from_result:
        builder.row(
            InlineKeyboardButton(
                text="◀️ Назад к результату",
                callback_data="result:last",
            )
        )
    else:
        builder.row(
            InlineKeyboardButton(text="✅ Начать викторину", callback_data="quiz:start")
        )
        builder.row(
            InlineKeyboardButton(text="🏠 Главное меню", callback_data="menu:main")
        )
    return builder.as_markup()


def get_adoption_text() -> str:
    return (
        "❤️ <b>Программа опеки «Клуб друзей»</b>\n\n"
        "Московский зоопарк приглашает стать опекуном одного из своих "
        "обитателей и внести вклад в сохранение биоразнообразия планеты.\n\n\n"
        "🐾 <b>Как стать опекуном?</b>\n\n"
        "<b>1. Выберите животное и заполните заявку на сайте зоопарка.</b>\n"
        "Определитесь, кто из обитателей зоопарка вам ближе всего\n\n"
        "<b>2. Определите сумму поддержки:</b>\n"
        "<b>• Полная опека:</b> покрывает 100% стоимости рациона в год.\n"
        "<b>• Частичная опека:</b> покрывает часть расходов на питание.\n\n"
        "<i>💡 Платежи можно вносить частями</i>\n\n"
        "<b>3. Затем мы с вами согласуем простой договор.</b>\n\n\n"
        "🎁 <b>В зависимости от уровня пожертвования, опекун получает:</b>\n\n"
        "• Именной сертификат опекуна\n"
        "• Табличка с вашим именем на вольере питомца\n"
        "• Регулярные новости о жизни и здоровье животного\n"
        "• Возможность посещать подопечного круглый год\n"
        "• Приглашения на специальные мероприятия зоопарка\n"
        "• И другое...\n\n\n"
        "👥 <b>Кто может стать опекуном?</b>\n\n"
        "Любой желающий: частное лицо, семья или компания. "
        "Опека — это отличный подарок для себя и близких!\n\n\n"
        "🌍 <b>Почему это важно?</b>\n\n"
        "При нынешних темпах развития цивилизации к 2050 году могут "
        "исчезнуть около 10 000 биологических видов. Ваша поддержка "
        "помогает зоопарку сохранять редких животных и возвращать их "
        "в естественную среду обитания.\n\n"
        "Например, лошади Пржевальского полностью исчезли в дикой природе "
        "и сохранились только благодаря зоопаркам.\n\n\n"
        "🔗 Оформить опеку можно на сайте зоопарка по кнопке ниже."
    )


async def _safe_edit(callback: CallbackQuery, state: FSMContext, text: str, keyboard):
    await send_replacing_last_bot_message(
        callback.message,
        state,
        text=text,
        reply_markup=keyboard,
    )


@router.callback_query(F.data == "adoption:info")
async def adoption_info(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    await _safe_edit(callback, state, get_adoption_text(), get_adoption_keyboard(from_result=False))


@router.callback_query(F.data == "adoption:info_from_result")
async def adoption_info_from_result(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    await _safe_edit(callback, state, get_adoption_text(), get_adoption_keyboard(from_result=True))


@router.message(Command("info"))
async def cmd_info(message: Message, state: FSMContext) -> None:
    await send_replacing_last_bot_message(
        message,
        state,
        text=get_adoption_text(),
        reply_markup=get_adoption_keyboard(from_result=False),
    )
