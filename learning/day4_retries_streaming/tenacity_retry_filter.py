#retry_if_exception_type()
import asyncio
import os

from groq import AsyncGroq, InternalServerError, RateLimitError,APIConnectionError,APITimeoutError
from tenacity import retry,retry_if_exception_type,stop_after_attempt,wait_exponential

from dotenv import load_dotenv
load_dotenv()
client = AsyncGroq(
    api_key=os.getenv("GROQ_API_KEY"),
    max_retries=0  #Groq has build-in retry so desabling for now
)

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=1, max=10),
    retry=retry_if_exception_type(
        (RateLimitError, InternalServerError,APITimeoutError,APIConnectionError)  #only retry if these errors are there 
    ))

async def get_response():

    response = await client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {"role": "user", "content": "What is the capital of China?"}
        ]
    )

    print(response.choices[0].message.content)    

asyncio.run(get_response())        