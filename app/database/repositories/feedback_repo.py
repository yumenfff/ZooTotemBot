from datetime import timezone, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models import Feedback


class FeedbackRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, user_id: int, message: str) -> Feedback:
        feedback = Feedback(
            user_id=user_id,
            message=message,
            status="NEW",
        )

        self.session.add(feedback)
        await self.session.commit()
        return feedback

    async def get_all(self) -> list[Feedback]:
        stmt = select(Feedback).order_by(Feedback.created_at.desc())
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_new(self) -> list[Feedback]:
        stmt = (
            select(Feedback)
            .where(Feedback.status == "NEW")
            .order_by(Feedback.created_at.desc())
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def update_status(self, feedback: Feedback, status: str) -> Feedback:
        feedback.status = status
        feedback.updated_at = datetime.now(timezone.utc)
        await self.session.commit()
        return feedback

    async def get_by_id(self, feedback_id: int) -> Feedback | None:
        stmt = select(Feedback).where(Feedback.id == feedback_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
