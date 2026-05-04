from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy import func, select

from app.database.models import QuizResult


class QuizRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def save_result(
            self,
            user_id: int,
            animal_id: int | None,
    ) -> QuizResult:
        result = QuizResult(
            user_id=user_id,
            animal_id=animal_id,
        )

        self.session.add(result)

        await self.session.commit()
        return result

    async def get_last_result(self, user_id: int) -> QuizResult | None:
        stmt = (
            select(QuizResult)
            .where(QuizResult.user_id == user_id)
            .options(selectinload(QuizResult.animal))
            .order_by(QuizResult.completed_at.desc())
        )

        result = await self.session.execute(stmt)
        return result.scalars().first()

    async def get_all_results(self) -> list[QuizResult]:
        stmt = select(QuizResult).order_by(QuizResult.completed_at.desc())
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_top_animals(self, limit: int = 3) -> list[tuple[int, int]]:
        stmt = (
            select(QuizResult.animal_id, func.count(QuizResult.id).label("cnt"))
            .where(QuizResult.animal_id.is_not(None))
            .group_by(QuizResult.animal_id)
            .order_by(func.count(QuizResult.id).desc())
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return [(row.animal_id, row.cnt) for row in result.all()]
