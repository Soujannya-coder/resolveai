
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ticket import Ticket
from app.models.conversation import Conversation
from app.schemas.ticket import TicketCreate


async def create_ticket(
    db: AsyncSession,
    ticket_data: TicketCreate,
    organization_id: UUID,
    customer_id: UUID,
) -> Ticket:

    try:
        new_ticket = Ticket(
            organization_id=organization_id,
            customer_id=customer_id,
            subject=ticket_data.subject,
            description=ticket_data.description,
            category=ticket_data.category,
            priority=ticket_data.priority,
        )

        db.add(new_ticket)

        await db.flush()

        new_conversation = Conversation(
            ticket_id=new_ticket.id,
        )

        db.add(new_conversation)

        await db.commit()
        await db.refresh(new_ticket)

        return new_ticket

    except Exception:
        await db.rollback()
        raise
