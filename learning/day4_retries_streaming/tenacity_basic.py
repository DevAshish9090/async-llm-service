#stop_after_attempt()
#wait_exponential()
import asyncio
import os

from dotenv import load_dotenv
from groq import AsyncGroq
from tenacity import retry, stop_after_attempt, wait_exponential

load_dotenv()

client = AsyncGroq(
    api_key=os.getenv("GROQ_API_KEY")
)

@retry(
        stop= stop_after_attempt(3),   #includes the initial try
        wait= wait_exponential(multiplier=1, min=1, max=10)  # This controls how long Tenacity waits before retrying a failed request
)      #min = never wait less than 1 sec , max = never wait more than 10 sec

async def get_response():

    response = await client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {"role": "user", "content": "What is the capital of China?"}
        ]
    )

    print(response.choices[0].message.content)    

asyncio.run(get_response())