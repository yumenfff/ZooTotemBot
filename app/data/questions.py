from typing import TypedDict


class AnswerOption(TypedDict):
    text: str
    weights: dict[str, int]


class Question(TypedDict):
    text: str
    options: list[AnswerOption]


QUESTIONS: list[Question] = [
    {
        "text": "Пятница, вечер. Твой план?",
        "options": [
            {"text": "🛁 Ванна, сериал, тишина", "weights": {"calm": 3, "comfort": 2}},
            {"text": "🎉 Бар с друзьями", "weights": {"social": 3, "active": 1}},
            {"text": "🌲 Прогулка в парке", "weights": {"nature": 3, "calm": 1}},
            {"text": "📚 Чтение или самообразование", "weights": {"intellect": 3, "observer": 1}},
        ],
    },
    {
        "text": "Вспыхнул конфликт. Твоя реакция?",
        "options": [
            {"text": "😶 Игнорирую и ухожу", "weights": {"calm": 3, "solo": 1}},
            {"text": "🧠 Анализирую и решаю", "weights": {"intellect": 3, "observer": 1}},
            {"text": "🦁 Отстаиваю своё жёстко", "weights": {"leader": 3, "strong": 2}},
            {"text": "🤝 Мирю всех любой ценой", "weights": {"social": 2, "care": 2, "loyalty": 1}},
        ],
    },
    {
        "text": "Новая компания незнакомцев. Ты...",
        "options": [
            {"text": "😄 Сразу в центре внимания", "weights": {"social": 3, "active": 1}},
            {"text": "👀 Наблюдаю издалека", "weights": {"observer": 2, "mystery": 1}},
            {"text": "👥 Держусь за одного друга", "weights": {"loyalty": 3, "care": 1}},
            {"text": "🏠 Лучше бы я был дома", "weights": {"solo": 3, "calm": 1}},
        ],
    },
    {
        "text": "Что для тебя главное в жизни?",
        "options": [
            {"text": "👨‍👩‍👧 Семья и близкие люди", "weights": {"care": 3, "loyalty": 3}},
            {"text": "🏆 Карьера и личный успех", "weights": {"leader": 3, "strong": 1}},
            {"text": "🌍 Гармония с природой", "weights": {"nature": 3, "calm": 1}},
            {"text": "🎨 Самовыражение и творчество", "weights": {"unique": 3, "grace": 1}},
        ],
    },
    {
        "text": "Как ты обычно принимаешь решения?",
        "options": [
            {"text": "📊 Долго всё просчитываю", "weights": {"intellect": 3, "observer": 2}},
            {"text": "⚡ Действую по интуиции", "weights": {"active": 2, "mystery": 2}},
            {"text": "🗣 Советуюсь со всеми", "weights": {"social": 2, "care": 2}},
            {"text": "🧘 Пусть всё идёт как идёт", "weights": {"calm": 3, "resilience": 1}},
        ],
    },
    {
        "text": "Что лучше всего заряжает энергией?",
        "options": [
            {"text": "🍕 Вкусно поесть", "weights": {"foodie": 3, "comfort": 2}},
            {"text": "💃 Танцы или спорт", "weights": {"active": 3, "grace": 1}},
            {"text": "💬 Душевный разговор", "weights": {"social": 3, "care": 1}},
            {"text": "🎨 Посещение музея или выставки", "weights": {"intellect": 2, "grace": 2}},
        ],
    },
    {
        "text": "На работе возникла сложная проблема. Ты...",
        "options": [
            {"text": "🤯 Ищу креативное решение", "weights": {"unique": 3, "intellect": 2}},
            {"text": "💪 Беру всё на себя", "weights": {"leader": 2, "strong": 2, "resilience": 1}},
            {"text": "🤝 Зову команду на помощь", "weights": {"social": 2, "loyalty": 2}},
            {"text": "☕ Делаю перерыв на кофе", "weights": {"calm": 2, "foodie": 1}},
        ],
    },
    {
        "text": "Твоё идеальное рабочее место?",
        "options": [
            {"text": "🏡 Уютный домашний офис", "weights": {"comfort": 3, "solo": 1}},
            {"text": "☕ Шумное коворкинг-кафе", "weights": {"social": 3, "active": 1}},
            {"text": "🌲 Офис с видом на лес", "weights": {"nature": 3, "calm": 1}},
            {"text": "🏢 Строгий кабинет начальника", "weights": {"leader": 2, "strong": 1}},
        ],
    },
    {
        "text": "Ты на вечеринке. Где ты?",
        "options": [
            {"text": "💃 В эпицентре танцпола", "weights": {"social": 3, "active": 2}},
            {"text": "🍷 В углу с интересным собеседником", "weights": {"observer": 2, "intellect": 2}},
            {"text": "🍰 Возле стола с закусками", "weights": {"foodie": 3, "comfort": 1}},
            {"text": "🚪 Уже еду домой", "weights": {"solo": 3, "mystery": 1}},
        ],
    },
    {
        "text": "Тебя кто-то сильно раздражает. Ты...",
        "options": [
            {"text": "😤 Говорю прямо в лицо", "weights": {"leader": 2, "strong": 2}},
            {"text": "🧘 Делаю вид, что не заметил", "weights": {"calm": 3, "resilience": 1}},
            {"text": "🚶 Молча ухожу подальше", "weights": {"solo": 3, "mystery": 1}},
            {"text": "🗣 Пытаюсь мягко объяснить", "weights": {"social": 2, "care": 2}},
        ],
    },
    {
        "text": "Насколько ты терпеливый человек?",
        "options": [
            {"text": "🧘 Могу ждать вечность", "weights": {"calm": 3, "resilience": 2}},
            {"text": "⚡ Нет, давай быстрее!", "weights": {"active": 3, "leader": 1}},
            {"text": "🎯 Терплю ради большой цели", "weights": {"intellect": 2, "observer": 2}},
            {"text": "🍿 Только если есть чем перекусить", "weights": {"foodie": 3, "comfort": 1}},
        ],
    },
    {
        "text": "Считаешь ли ты себя уникальным?",
        "options": [
            {"text": "✨ Да, я не такой как все", "weights": {"unique": 3, "mystery": 2}},
            {"text": "🤝 Я часть большого целого", "weights": {"social": 2, "loyalty": 2}},
            {"text": "👑 Я лучший в своём деле", "weights": {"leader": 2, "strong": 2}},
            {"text": "🌿 Просто живу в кайф", "weights": {"calm": 3, "nature": 1}},
        ],
    },
    {
        "text": "Идеальный отпуск — это...",
        "options": [
            {"text": "🏖 Лежать на пляже и ничего не делать", "weights": {"calm": 3, "comfort": 2}},
            {"text": "🎒 Экспедиция в джунгли", "weights": {"active": 3, "nature": 2}},
            {"text": "🏰 Культурный тур по городам", "weights": {"intellect": 2, "grace": 2}},
            {"text": "🏠 Дом с семьёй и шашлыки", "weights": {"care": 3, "loyalty": 2}},
        ],
    },
    {
        "text": "Как тебя описывают друзья?",
        "options": [
            {"text": "🌟 Загадочный и непредсказуемый", "weights": {"mystery": 3, "unique": 2}},
            {"text": "😊 Душа компании и опора", "weights": {"social": 3, "care": 1}},
            {"text": "👑 Лидер и авторитет", "weights": {"leader": 3, "strong": 1}},
            {"text": "🍃 Спокойный и надёжный", "weights": {"calm": 2, "loyalty": 2}},
        ],
    },
    {
        "text": "Выбери идеальный ужин:",
        "options": [
            {"text": "🥗 Лёгкий салат и фрукты", "weights": {"nature": 2, "grace": 2}},
            {"text": "🥩 Стейк или мясо гриль", "weights": {"strong": 3, "active": 1}},
            {"text": "🍰 Огромный кусок торта", "weights": {"foodie": 3, "comfort": 2}},
            {"text": "🍱 Домашняя еда с любовью", "weights": {"care": 2, "loyalty": 2}},
        ],
    },
]
