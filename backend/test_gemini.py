import asyncio

from app.ai.gemini_service import generate_ai_response


async def main():
    response = await generate_ai_response(
        "Briefly introduce yourself as a customer support AI assistant."
    )

    print("\nGemini response:")
    print(response)


if __name__ == "__main__":
    asyncio.run(main())