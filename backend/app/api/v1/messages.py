
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.user import User
from app.models.ticket import Ticket
from app.models.conversation import Conversation
from app.models.message import Message
from app.schemas.message import MessageCreate, MessageResponse
from app.ai.gemini_service import generate_ai_response


router = APIRouter()


@router.post(
    "/{ticket_id}/messages",
    response_model=MessageResponse,
    status_code=201,
)
async def create_message(
    ticket_id: UUID,
    message_data: MessageCreate,
    db: AsyncSession = Depends(get_db),
):
    # Temporary development identity.
    result = await db.execute(select(User).limit(1))
    customer = result.scalar_one_or_none()

    if customer is None:
        raise HTTPException(
            status_code=400,
            detail="No customer exists.",
        )

    # Verify ticket ownership.
    result = await db.execute(
        select(Ticket).where(
            Ticket.id == ticket_id,
            Ticket.organization_id == customer.organization_id,
            Ticket.customer_id == customer.id,
        )
    )
    ticket = result.scalar_one_or_none()

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found.",
        )

    # Find the conversation.
    result = await db.execute(
        select(Conversation).where(
            Conversation.ticket_id == ticket.id
        )
    )
    conversation = result.scalar_one_or_none()

    if conversation is None:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found.",
        )

    # Save the customer's latest message.
    new_message = Message(
        conversation_id=conversation.id,
        role="customer",
        content=message_data.content,
    )

    db.add(new_message)
    await db.commit()
    await db.refresh(new_message)

    # Retrieve conversation history, including the latest message.
    result = await db.execute(
        select(Message)
        .where(Message.conversation_id == conversation.id)
        .order_by(Message.created_at.asc(), Message.id.asc())
    )

    conversation_messages = result.scalars().all()

    # Convert database messages into Gemini-compatible input.
    history = [
        {
            "role": message.role,
            "content": message.content,
        }
        for message in conversation_messages
    ]

    # Generate an AI response using the full conversation history.
    try:
        ai_content = await generate_ai_response(history)

        if not ai_content.strip():
            raise RuntimeError("Gemini returned an empty response.")

        # Save the AI response.
        ai_message = Message(
            conversation_id=conversation.id,
            role="assistant",
            content=ai_content,
        )

        db.add(ai_message)
        await db.commit()
        await db.refresh(ai_message)

        return ai_message

    except Exception as exc:
        print(f"AI response generation failed: {exc}")

        # The customer message remains saved.
        return new_message


@router.get(
    "/{ticket_id}/messages",
    response_model=list[MessageResponse],
)
async def get_conversation_messages(
    ticket_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    # Temporary development identity.
    result = await db.execute(select(User).limit(1))
    customer = result.scalar_one_or_none()

    if customer is None:
        raise HTTPException(
            status_code=400,
            detail="No customer exists.",
        )

    # Verify ticket ownership.
    result = await db.execute(
        select(Ticket).where(
            Ticket.id == ticket_id,
            Ticket.organization_id == customer.organization_id,
            Ticket.customer_id == customer.id,
        )
    )
    ticket = result.scalar_one_or_none()

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found.",
        )

    # Find the conversation.
    result = await db.execute(
        select(Conversation).where(
            Conversation.ticket_id == ticket.id
        )
    )
    conversation = result.scalar_one_or_none()

    if conversation is None:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found.",
        )

    # Retrieve messages in chronological order.
    result = await db.execute(
        select(Message)
        .where(Message.conversation_id == conversation.id)
        .order_by(Message.created_at.asc(), Message.id.asc())
    )

    messages = result.scalars().all()

    return messages
