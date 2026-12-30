import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from groq import AsyncGroq

load_dotenv()

client = AsyncGroq(api_key=os.getenv("GROQ_API_KEY"), max_retries=0)

app = FastAPI()


@app.get("/stream")
async def stream(prompt: str):
    llm_stream = await client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[{"role": "user", "content": prompt}],
        stream=True,  #response in chunks 
    )

    async def token_gen():
        async for chunk in llm_stream:
            text = chunk.choices[0].delta.content
            if text:
                yield text

    return StreamingResponse(token_gen(), media_type="text/plain")


# curl.exe -N "http://127.0.0.1:8000/stream?prompt=explain+what+an+API+is+in+5+sentences"