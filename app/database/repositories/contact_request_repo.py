from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models import ContactRequest


class ContactRequestRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, user_id: int, animal_name: str | None = None) -> ContactRequest:
        request = ContactRequest(
            user_id=user_id,
            animal_name=animal_name,
            status="NEW",
        )
        self.session.add(request)
        await self.session.commit()
        return request

    async def get_new(self) -> list[ContactRequest]:
        stmt = (
            select(ContactRequest)
            .where(ContactRequest.status == "NEW")
            .order_by(ContactRequest.created_at.desc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_id(self, request_id: int) -> ContactRequest | None:
        stmt = select(ContactRequest).where(ContactRequest.id == request_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def update_status(self, request: ContactRequest, status: str) -> ContactRequest:
        request.status = status
        request.updated_at = datetime.now(timezone.utc)
        await self.session.commit()
        return request
