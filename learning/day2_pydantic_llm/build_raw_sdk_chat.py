import asyncio
import os

from dotenv import load_dotenv
from openai import AsyncOpenAI
from pydantic import BaseModel

from dotenv import load_dotenv
load_dotenv()

MODEL = "openai/gpt-oss-120b"

client = AsyncOpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=os.environ["GROQ_API_KEY"],
)

class Message(BaseModel):
    role: str = "user"
    content: str


async def main():
    messages = [Message(role="user", content="Who is Virat Kohli?")]

    response = await client.chat.completions.create(
        model=MODEL,
        messages=[i.model_dump() for i in messages],  # model_dump()- pydantic object to dict
        temperature=0,
    )

    # print(response.choices[0].message.content)
    # print(response.usage)
    print(messages)  #[Message(role='user', content='Who is Virat Kohli?')] - pydantic obj


asyncio.run(main())
