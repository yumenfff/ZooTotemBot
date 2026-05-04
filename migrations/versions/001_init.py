"""init

Revision ID: 001
Revises:
Create Date: 2026-05-01

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = '001'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TRAITS_DATA = [
    {"code": "calm", "name": "Спокойствие", "description": "Любит тишину и комфорт"},
    {"code": "social", "name": "Общительность", "description": "Любит компании и друзей"},
    {"code": "leader", "name": "Лидерство", "description": "Ведет за собой, уверен в себе"},
    {"code": "solo", "name": "Независимость", "description": "Ценит одиночество и свободу"},
    {"code": "active", "name": "Активность", "description": "Полон энергии и движения"},
    {"code": "intellect", "name": "Интеллект", "description": "Любит думать и анализировать"},
    {"code": "care", "name": "Забота", "description": "Ценит семью и близких"},
    {"code": "comfort", "name": "Уют", "description": "Любит мягкое, теплое и вкусное"},
    {"code": "nature", "name": "Природа", "description": "Чувствует связь с лесом и водой"},
    {"code": "foodie", "name": "Гурман", "description": "Любит вкусно поесть"},
    {"code": "unique", "name": "Уникальность", "description": "Не такой как все, оригинален"},
    {"code": "observer", "name": "Наблюдательность", "description": "Внимателен к деталям"},
    {"code": "playful", "name": "Игривость", "description": "Любит шутить и резвиться"},
    {"code": "strong", "name": "Сила", "description": "Мощный и выносливый"},
    {"code": "grace", "name": "Грация", "description": "Элегантен и красив в движениях"},
    {"code": "mystery", "name": "Загадочность", "description": "Скрытен и таинственен"},
    {"code": "loyalty", "name": "Верность", "description": "Предан своей стае или друзьям"},
    {"code": "resilience", "name": "Выносливость", "description": "Приспосабливается к любым условиям"},
]

ANIMALS_DATA = [
    {
        "code": "capybara",
        "name_ru": "Капибара",
        "description": (
            "Ты — настоящий магнит для друзей и мастер дзена! 🌿 Как и капибара, ты излучаешь такое спокойствие, "
            "что рядом с тобой чувствуют себя комфортно даже самые разные люди. Ты не любишь суету, ценишь уют "
            "и умеешь наслаждаться моментом.\n\n"
            "Интересный факт: Капибары — самые социальные грызуны в мире. На их спинах часто сидят птицы, "
            "а в воде они мирно соседствуют с крокодилами. Их секрет — абсолютное дружелюбие."
        ),
        "adoption_text": (
            "Хочешь поддержать этого «дипломата» животного мира? Стань опекуном капибары! "
            "Твоя помощь обеспечит ей свежие арбузы и тыквы, чтобы она и дальше дарила нам уроки спокойствия. 🍉"
        ),
        "traits": ["calm", "social", "comfort", "foodie", "nature"],
    },
    {
        "code": "alpaca",
        "name_ru": "Альпака",
        "description": (
            "Ты мягкий и добрый снаружи, но с твердым стержнем внутри! 🦙 Как альпака, ты очень ценишь близких "
            "людей и комфорт, но если твои границы нарушают — ты твердо даешь об этом знать. Ты надежный друг, "
            "который всегда придет на помощь своей «стае».\n\n"
            "Интересный факт: Шерсть альпаки в 7 раз теплее овечьей и совершенно гипоаллергенна. "
            "Природа буквально создала их, чтобы согревать окружающих."
        ),
        "adoption_text": (
            "Поддержи это удивительное животное! Став опекуном альпаки, ты поможешь обеспечить ей тепло "
            "и заботу, которые она так щедро дарит людям. 🧶"
        ),
        "traits": ["comfort", "social", "care", "loyalty", "calm"],
    },
    {
        "code": "dhole",
        "name_ru": "Красный волк",
        "description": (
            "Ты — верный лидер и командный игрок с горячим сердцем! 🐺 Как красный волк, ты знаешь цену "
            "дружбе и никогда не бросаешь своих в беде. Ты активен, решителен и умеешь работать в команде, "
            "достигая целей, которые другим не под силу.\n\n"
            "Интересный факт: Красные волки — одни из самых социальных хищников. Они общаются с помощью "
            "сложных звуков, напоминающих птичье щебетание, и совместно заботятся о щенках."
        ),
        "adoption_text": (
            "Этот редкий вид нуждается в нашей поддержке. Стань опекуном красного волка и внеси вклад "
            "в сохранение уникальной стаи, которая учит нас верности и силе единства. 🐾"
        ),
        "traits": ["social", "loyalty", "care", "active", "leader"],
    },
    {
        "code": "flamingo",
        "name_ru": "Розовый фламинго",
        "description": (
            "Ты ярок, грациозен и умеешь стоять на своём! 🦩 Как фламинго, ты не боишься выделяться из толпы "
            "и притягиваешь взгляды своим стилем. Ты общителен, любишь быть в центре событий, но при этом "
            "знаешь, когда нужно сохранить достоинство и покой.\n\n"
            "Интересный факт: Фламинго рождаются серыми, а розовеют только благодаря особым пигментам "
            "из рачков и водорослей, которые они едят. То есть их цвет — это результат их рациона!"
        ),
        "adoption_text": (
            "Помоги фламинго сиять! Стань опекуном этой изящной птицы и обеспечь ей правильное питание, "
            "чтобы она продолжала радовать нас своей неземной красотой. ✨"
        ),
        "traits": ["grace", "social", "unique", "foodie", "observer"],
    },
    {
        "code": "binturong",
        "name_ru": "Бинтуронг",
        "description": (
            "Ты — загадочная личность с отличным чувством юмора! 🍿 Как бинтуронг, ты необычен и непредсказуем. "
            "Люди тянутся к тебе, потому что с тобой никогда не скучно, а твоя аура успокаивает "
            "(не зря бинтуронг пахнет свежим попкорном!). Ты ценишь свободу и умеешь находить выход "
            "из любых ситуаций.\n\n"
            "Интересный факт: Бинтуронг — одно из немногих млекопитающих, которое может висеть на хвосте, "
            "как обезьяна. А его запах попкорна — это уникальный химический маркер, которым он метит территорию."
        ),
        "adoption_text": (
            "Поддержи этого «попкорнового» зверя! Стань опекуном бинтуронга и помоги сохранить один из самых "
            "удивительных и малоизученных видов в Московском зоопарке. 🌳"
        ),
        "traits": ["mystery", "unique", "nature", "solo", "observer"],
    },
    {
        "code": "cobra",
        "name_ru": "Королевская кобра",
        "description": (
            "Ты умен, проницателен и всегда на шаг впереди! 🐍 Как королевская кобра, ты предпочитаешь сначала "
            "наблюдать и анализировать, а потом действовать точно в цель. Ты не тратишь энергию попусту "
            "и обладаешь врожденной мудростью и самоконтролем.\n\n"
            "Интересный факт: Это единственная змея в мире, которая строит гнездо для своих яиц и охраняет "
            "их до самого вылупления детенышей. Настоящий пример заботы и ответственности!"
        ),
        "adoption_text": (
            "Помоги содержать эту величественную красавицу в лучших условиях. Стань опекуном королевской "
            "кобры и поддержи программу сохранения самых умных рептилий планеты. 🧠"
        ),
        "traits": ["intellect", "observer", "solo", "mystery", "leader"],
    },
    {
        "code": "giraffe",
        "name_ru": "Жираф",
        "description": (
            "Ты видишь мир шире других и всегда держишь голову высоко! 🦒 Как жираф, ты обладаешь уникальным "
            "взглядом на вещи и замечаешь детали, недоступные остальным. Ты спокоен, благороден и идешь "
            "по жизни в своем ритме, не обращая внимания на суету внизу.\n\n"
            "Интересный факт: У жирафа самое большое сердце среди наземных животных (около 11 кг!), "
            "чтобы прокачивать кровь на такую высоту. А спят они всего по 30 минут в сутки!"
        ),
        "adoption_text": (
            "Поддержи этого гиганта! Стань опекуном жирафа и помоги обеспечить ему тонны любимых листьев. "
            "Твоя забота позволит ему и дальше смотреть на мир свысока. 🌿"
        ),
        "traits": ["observer", "grace", "unique", "calm", "nature"],
    },
    {
        "code": "tiger",
        "name_ru": "Амурский тигр",
        "description": (
            "Ты — сила, независимость и благородство! 🐯 Как амурский тигр, ты самодостаточен и уверен в себе. "
            "Ты не ищешь чужого одобрения, а строишь свою жизнь по собственным правилам. Твоя внутренняя "
            "мощь сочетается с удивительной грацией и терпением.\n\n"
            "Интересный факт: Амурский тигр — единственная кошка, которая любит воду и отлично плавает. "
            "В дикой природе осталось всего около 600 особей, поэтому каждый тигр на вес золота."
        ),
        "adoption_text": (
            "Стань частью истории спасения этого вида! Стань опекуном амурского тигра и внеси личный вклад "
            "в то, чтобы эти великолепные хищники продолжали жить на нашей планете. 👑"
        ),
        "traits": ["solo", "leader", "strong", "observer", "mystery"],
    },
]


def upgrade() -> None:
    op.create_table(
        'traits',
        sa.Column('code', sa.String(), nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('description', sa.String(), nullable=True),
        sa.PrimaryKeyConstraint('code')
    )
    op.create_table(
        'animals',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('code', sa.String(), nullable=False),
        sa.Column('name_ru', sa.String(), nullable=False),
        sa.Column('description', sa.String(), nullable=False),
        sa.Column('adoption_text', sa.String(), nullable=False),
        sa.Column('image_file_id', sa.String(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_animals_code'), 'animals', ['code'], unique=True)
    op.create_table(
        'users',
        sa.Column('id', sa.BigInteger(), nullable=False),
        sa.Column('username', sa.String(), nullable=True),
        sa.Column('first_name', sa.String(), nullable=False),
        sa.Column('language_code', sa.String(), nullable=True),
        sa.Column('is_admin', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_table(
        'animal_traits',
        sa.Column('animal_id', sa.Integer(), nullable=False),
        sa.Column('trait_code', sa.String(), nullable=False),
        sa.ForeignKeyConstraint(['animal_id'], ['animals.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['trait_code'], ['traits.code'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('animal_id', 'trait_code')
    )
    op.create_table(
        'feedbacks',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.BigInteger(), nullable=False),
        sa.Column('message', sa.Text(), nullable=False),
        sa.Column('status', sa.String(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_table(
        'contact_requests',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.BigInteger(), nullable=False),
        sa.Column('animal_name', sa.String(), nullable=True),
        sa.Column('status', sa.String(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_table(
        'quiz_results',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.BigInteger(), nullable=False),
        sa.Column('animal_id', sa.Integer(), nullable=True),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['animal_id'], ['animals.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )

    conn = op.get_bind()

    conn.execute(
        sa.text(
            "INSERT INTO traits (code, name, description) "
            "VALUES (:code, :name, :description) "
            "ON CONFLICT (code) DO NOTHING"
        ),
        TRAITS_DATA,
    )

    for animal in ANIMALS_DATA:
        conn.execute(
            sa.text(
                "INSERT INTO animals (code, name_ru, description, adoption_text, image_file_id, is_active) "
                "VALUES (:code, :name_ru, :description, :adoption_text, NULL, TRUE) "
                "ON CONFLICT (code) DO NOTHING"
            ),
            {
                "code": animal["code"],
                "name_ru": animal["name_ru"],
                "description": animal["description"],
                "adoption_text": animal["adoption_text"],
            },
        )

        for trait_code in animal["traits"]:
            conn.execute(
                sa.text(
                    "INSERT INTO animal_traits (animal_id, trait_code) "
                    "SELECT a.id, :trait_code FROM animals a WHERE a.code = :animal_code "
                    "ON CONFLICT DO NOTHING"
                ),
                {"trait_code": trait_code, "animal_code": animal["code"]},
            )


def downgrade() -> None:
    op.drop_table('quiz_results')
    op.drop_table('contact_requests')
    op.drop_table('feedbacks')
    op.drop_table('animal_traits')
    op.drop_table('users')
    op.drop_index(op.f('ix_animals_code'), table_name='animals')
    op.drop_table('animals')
    op.drop_table('traits')
