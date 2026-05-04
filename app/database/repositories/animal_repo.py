from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database.models import Animal, AnimalTrait


class AnimalRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_all_active(self) -> list[Animal]:
        stmt = (
            select(Animal)
            .where(Animal.is_active.is_(True))
            .options(
                selectinload(Animal.traits).selectinload(AnimalTrait.trait)
            )
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_by_id(self, animal_id: int) -> Animal | None:
        stmt = (
            select(Animal)
            .where(Animal.id == animal_id)
            .options(
                selectinload(Animal.traits).selectinload(AnimalTrait.trait)
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_code(self, code: str) -> Animal | None:
        stmt = (
            select(Animal)
            .where(Animal.code == code)
            .options(
                selectinload(Animal.traits).selectinload(AnimalTrait.trait)
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create(
            self,
            code: str,
            name_ru: str,
            description: str,
            adoption_text: str,
            image_file_id: str,
            trait_codes: list[str],
    ) -> Animal:
        animal = Animal(
            code=code,
            name_ru=name_ru,
            description=description,
            adoption_text=adoption_text,
            image_file_id=image_file_id,
        )
        self.session.add(animal)
        await self.session.flush()

        for trait_code in trait_codes:
            relation = AnimalTrait(
                animal_id=animal.id,
                trait_code=trait_code,
            )
            self.session.add(relation)

        await self.session.commit()
        return animal

    async def update_image(self, animal: Animal, new_file_id: str) -> Animal:
        animal.image_file_id = new_file_id
        await self.session.commit()
        return animal

    async def update_name(self, animal: Animal, new_name: str) -> Animal:
        animal.name_ru = new_name
        await self.session.commit()
        return animal

    async def update_description(self, animal: Animal, new_description: str) -> Animal:
        animal.description = new_description
        await self.session.commit()
        return animal

    async def update_adoption_text(self, animal: Animal, new_adoption_text: str) -> Animal:
        animal.adoption_text = new_adoption_text
        await self.session.commit()
        return animal

    async def deactivate(self, animal: Animal) -> None:
        animal.is_active = False
        await self.session.commit()

    async def activate(self, animal: Animal) -> None:
        animal.is_active = True
        await self.session.commit()

    async def get_all(self) -> list[Animal]:
        stmt = (
            select(Animal)
            .options(
                selectinload(Animal.traits).selectinload(AnimalTrait.trait)
            )
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def update_traits(self, animal: Animal, trait_codes: list[str]) -> Animal:
        from sqlalchemy import delete
        await self.session.execute(
            delete(AnimalTrait).where(AnimalTrait.animal_id == animal.id)
        )
        await self.session.flush()

        for trait_code in trait_codes:
            relation = AnimalTrait(
                animal_id=animal.id,
                trait_code=trait_code,
            )
            self.session.add(relation)

        await self.session.commit()
        return animal

    async def delete(self, animal: Animal) -> None:
        await self.session.delete(animal)
        await self.session.commit()
