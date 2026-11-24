
import asyncio

from google import genai
from google.genai import types

from app.core.config import settings


if not settings.GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY is missing from the environment.")

client = genai.Client(
    api_key=settings.GEMINI_API_KEY
)


async def generate_ai_response(messages: list[dict]) -> str:
    try:
        print("Sending conversation history to Gemini...")

        conversation = []

        for message in messages:
            role = "model" if message["role"] == "assistant" else "user"

            conversation.append(
                types.Content(
                    role=role,
                    parts=[types.Part(text=message["content"])],
                )
            )

        response = await asyncio.wait_for(
            client.aio.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=conversation,
                config=types.GenerateContentConfig(
                    system_instruction=(
                        "You are ResolveAI, a helpful customer support assistant. "
                        "Respond professionally, empathetically, and concisely. "
                        "Use the conversation history to understand context. "
                        "Do not invent order details, account information, or actions "
                        "that you have not actually performed."
                    ),
                    http_options=types.HttpOptions(
                        timeout=30000
                    ),
                ),
            ),
            timeout=35,
        )

        print("Gemini response received!")

        return response.text or ""

    except asyncio.TimeoutError:
        raise RuntimeError(
            "Gemini request timed out after 35 seconds."
        )
