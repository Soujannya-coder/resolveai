import asyncio

from sqlalchemy import select

from app.db.session import AsyncSessionLocal
from app.models.organization import Organization
from app.models.user import User


async def seed_database():
    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(Organization).where(
                Organization.slug == "resolveai-demo"
            )
        )
        organization = result.scalar_one_or_none()

        if organization is None:
            organization = Organization(
                name="ResolveAI Demo",
                slug="resolveai-demo",
            )
            db.add(organization)
            await db.flush()

        result = await db.execute(
            select(User).where(
                User.email == "customer@resolveai.local"
            )
        )
        customer = result.scalar_one_or_none()

        if customer is None:
            customer = User(
                organization_id=organization.id,
                full_name="Demo Customer",
                email="customer@resolveai.local",
                hashed_password="temporary-not-for-login",
                role="customer",
            )
            db.add(customer)

        await db.commit()

        print("Development data created successfully!")
        print(f"Organization ID: {organization.id}")
        print(f"Customer ID: {customer.id}")


if __name__ == "__main__":
    asyncio.run(seed_database())
