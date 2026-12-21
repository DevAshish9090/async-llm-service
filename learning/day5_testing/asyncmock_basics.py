# AsyncMock

import asyncio
from unittest.mock import AsyncMock, MagicMock


async def main():
    fake_llm = MagicMock()  #fake LLM client
    fake_response = MagicMock()
    fake_response.choices[0].message.content = "Yo wassup"

    fake_llm.chat.completions.create = AsyncMock(  #creates a fake object
        return_value=fake_response
    )

    response = await fake_llm.chat.completions.create(  #Call the fake LLM
        model="fake-model",
        messages=[{"role": "user", "content": "Hello"}]
    )

    print(response.choices[0].message.content)  #Extract the response


asyncio.run(main())