
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.models.ticket import Ticket
from app.schemas.ticket import (
    TicketCreate,
    TicketResponse,
    TicketListResponse,
    TicketStatusUpdate,
)
from app.services.ticket_service import create_ticket


router = APIRouter()


@router.post("/", response_model=TicketResponse, status_code=201)
async def create_customer_ticket(
    ticket_data: TicketCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ticket = await create_ticket(
        db=db,
        ticket_data=ticket_data,
        organization_id=current_user.organization_id,
        customer_id=current_user.id,
    )

    return ticket


@router.get("/", response_model=TicketListResponse)
async def list_customer_tickets(
    status: Optional[str] = Query(default=None),
    priority: Optional[str] = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = select(Ticket).where(
        Ticket.organization_id == current_user.organization_id,
        Ticket.customer_id == current_user.id,
    )

    count_query = select(func.count(Ticket.id)).where(
        Ticket.organization_id == current_user.organization_id,
        Ticket.customer_id == current_user.id,
    )

    if status:
        query = query.where(Ticket.status == status)
        count_query = count_query.where(Ticket.status == status)

    if priority:
        query = query.where(Ticket.priority == priority)
        count_query = count_query.where(Ticket.priority == priority)

    total_result = await db.execute(count_query)
    total = total_result.scalar_one()

    query = (
        query.order_by(Ticket.created_at.desc())
        .offset(skip)
        .limit(limit)
    )

    result = await db.execute(query)
    tickets = result.scalars().all()

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "items": tickets,
    }


@router.patch("/{ticket_id}/status", response_model=TicketResponse)
async def update_ticket_status(
    ticket_id: UUID,
    status_data: TicketStatusUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Ticket).where(
            Ticket.id == ticket_id,
            Ticket.organization_id == current_user.organization_id,
            Ticket.customer_id == current_user.id,
        )
    )

    ticket = result.scalar_one_or_none()

    if ticket is None:
        from fastapi import HTTPException
        raise HTTPException(
            status_code=404,
            detail="Ticket not found.",
        )

    ticket.status = status_data.status

    await db.commit()
    await db.refresh(ticket)

    return ticket
