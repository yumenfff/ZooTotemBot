from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database.models import User


class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    @staticmethod
    def _is_admin_user(user_id: int) -> bool:
        return user_id == settings.ADMIN_ID

    async def get_by_id(self, user_id: int) -> User | None:
        stmt = select(User).where(User.id == user_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create(
            self,
            user_id: int,
            first_name: str,
            username: str | None = None,
            language_code: str | None = None,
    ) -> User:
        user = User(
            id=user_id,
            first_name=first_name,
            username=username,
            language_code=language_code,
            is_admin=self._is_admin_user(user_id),
        )
        self.session.add(user)
        await self.session.commit()
        return user

    async def get_or_create(
            self,
            user_id: int,
            first_name: str,
            username: str | None = None,
            language_code: str | None = None,
    ) -> User:
        user = await self.get_by_id(user_id)

        if user:
            changed = False

            if user.first_name != first_name:
                user.first_name = first_name
                changed = True
            if user.username != username:
                user.username = username
                changed = True
            if user.language_code != language_code:
                user.language_code = language_code
                changed = True

            should_be_admin = self._is_admin_user(user_id)
            if user.is_admin != should_be_admin:
                user.is_admin = should_be_admin
                changed = True

            if changed:
                await self.session.commit()
            return user

        return await self.create(
            user_id=user_id,
            first_name=first_name,
            username=username,
            language_code=language_code,
        )

    async def update(
            self,
            user: User,
            first_name: str | None = None,
            username: str | None = None,
            language_code: str | None = None,
    ) -> User:
        if first_name is not None:
            user.first_name = first_name
        if username is not None:
            user.username = username
        if language_code is not None:
            user.language_code = language_code

        user.is_admin = self._is_admin_user(user.id)

        await self.session.commit()
        return user

    async def get_all(self) -> list[User]:
        stmt = select(User).order_by(User.created_at.desc())
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
