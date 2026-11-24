
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.organization import Organization
from app.models.user import User
from app.schemas.auth import (
    UserRegister,
    UserResponse,
    UserLogin,
    TokenResponse,
)
from app.core.security import (
    get_password_hash,
    verify_password,
    create_access_token,
)

router = APIRouter()


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register(
    user_data: UserRegister,
    db: AsyncSession = Depends(get_db),
):
    try:
        result = await db.execute(
            select(Organization).where(
                Organization.slug == user_data.organization_slug
            )
        )
        organization = result.scalar_one_or_none()

        if organization is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Organization slug already exists.",
            )

        organization = Organization(
            name=user_data.organization_name,
            slug=user_data.organization_slug,
        )

        db.add(organization)
        await db.flush()

        result = await db.execute(
            select(User).where(
                User.organization_id == organization.id,
                User.email == str(user_data.email).lower(),
            )
        )

        existing_user = result.scalar_one_or_none()

        if existing_user is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered.",
            )

        hashed_password = get_password_hash(user_data.password)

        new_user = User(
            organization_id=organization.id,
            full_name=user_data.full_name,
            email=str(user_data.email).lower(),
            hashed_password=hashed_password,
            role="admin",
        )

        db.add(new_user)

        await db.commit()
        await db.refresh(new_user)

        return UserResponse(
            id=str(new_user.id),
            organization_id=str(new_user.organization_id),
            full_name=new_user.full_name,
            email=new_user.email,
            role=new_user.role,
        )

    except HTTPException:
        await db.rollback()
        raise

    except Exception:
        await db.rollback()
        raise


@router.post(
    "/login",
    response_model=TokenResponse,
)
async def login(
    user_data: UserLogin,
    db: AsyncSession = Depends(get_db),
):
    # Find the organization using its slug.
    result = await db.execute(
        select(Organization).where(
            Organization.slug == user_data.organization_slug
        )
    )
    organization = result.scalar_one_or_none()

    if organization is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid organization slug, email, or password.",
        )

    # Find the user within that organization.
    result = await db.execute(
        select(User).where(
            User.organization_id == organization.id,
            User.email == str(user_data.email).lower(),
        )
    )
    user = result.scalar_one_or_none()

    print("Organization found:", organization is not None)
    print("User found:", user is not None)

    if user is not None:
        password_matches = verify_password(
            user_data.password,
            user.hashed_password
        )   
    print("Password matches:", password_matches)

    # Verify the password.
    if user is None or not password_matches:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid organization slug, email, or password.",
        )


    # Generate a JWT access token.
    access_token = create_access_token(
        subject=str(user.id)
    )

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
    )
