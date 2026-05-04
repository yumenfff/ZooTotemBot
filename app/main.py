import asyncio
import logging
import sys
import os

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    InlineQuery,
    InlineQueryResultCachedPhoto,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)

from app.config import settings
from app.database.connection import async_session_maker

# === Импорт роутеров ===
from app.handlers import (
    start,
    quiz,
    result,
    feedback,
    adoption,
    admin,
)

logger = logging.getLogger(__name__)


async def on_startup(bot: Bot) -> None:
    try:
        await bot.send_message(
            settings.ADMIN_ID,
            "✅ Бот запущен и готов к работе.",
        )
    except Exception as e:
        logger.error(f"Failed to send startup message: {e}")
    logger.info("Bot started successfully.")


async def main() -> None:
    os.makedirs("logs", exist_ok=True)

    # === Настройка логирования ===
    logging.basicConfig(
        level=settings.LOG_LEVEL,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler("logs/bot.log", encoding="utf-8"),
        ],
    )

    # === Инициализация бота ===
    bot = Bot(
        token=settings.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )

    # === Хранилище FSM ===
    storage = MemoryStorage()

    # === Диспетчер ===
    dp = Dispatcher(storage=storage)

    # === Inline handler для шеринга результата ===
    @dp.inline_query()
    async def inline_share(inline_query: InlineQuery) -> None:
        user_id = inline_query.from_user.id

        try:
            async with async_session_maker() as session:
                from app.database.repositories.quiz_repo import QuizRepository
                quiz_repo = QuizRepository(session)
                last_result = await quiz_repo.get_last_result(user_id)

            if last_result is None or last_result.animal is None:
                await inline_query.answer(
                    [],
                    is_personal=True,
                    cache_time=1,
                    switch_pm_text="Сначала пройди викторину! 🐾",
                    switch_pm_parameter="start",
                )
                return

            animal = last_result.animal
            bot_link = f"https://t.me/SF_Zoo_Totem_Bot?start=ref_{user_id}"

            caption = (
                f"🐾 Моё тотемное животное — <b>{animal.name_ru}</b>!\n\n"
                f"Я узнал это в викторине от Московского зоопарка. 🦒🐍🐯\n\n"
                f"А, какое у тебя?"
            )

            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(
                    text="🐾 Узнать своё тотемное животное",
                    url=bot_link,
                )]
            ])

            results = []

            if animal.image_file_id:
                results.append(
                    InlineQueryResultCachedPhoto(
                        id="share_result",
                        photo_file_id=animal.image_file_id,
                        title=f"Моё тотемное животное — {animal.name_ru}!",
                        caption=caption,
                        parse_mode="HTML",
                        reply_markup=keyboard,
                    )
                )

            await inline_query.answer(
                results,
                is_personal=True,
                cache_time=1,
            )

        except Exception as e:
            logger.error(f"Ошибка в inline_share: {e}", exc_info=True)
            await inline_query.answer([], is_personal=True, cache_time=1)

    # === Регистрация роутеров ===
    dp.include_router(start.router)
    dp.include_router(quiz.router)
    dp.include_router(result.router)
    dp.include_router(feedback.router)
    dp.include_router(adoption.router)
    dp.include_router(admin.router)

    # === Хуки старта и остановки ===
    dp.startup.register(on_startup)

    # === Запуск polling ===
    logger.info("Starting polling...")

    try:
        await dp.start_polling(
            bot,
            allowed_updates=dp.resolve_used_update_types(),
        )
    except asyncio.CancelledError:
        logger.info("Polling cancelled.")
    except Exception as e:
        logger.error(f"Error during polling: {e}", exc_info=True)
    finally:
        await bot.session.close()
        logger.info("Bot session closed.")


if __name__ == "__main__":
    asyncio.run(main())
