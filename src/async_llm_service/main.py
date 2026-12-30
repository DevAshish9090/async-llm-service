import os

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from groq import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AsyncGroq,
    InternalServerError,
    RateLimitError,
)
from pydantic import BaseModel, ValidationError
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

load_dotenv()

app = FastAPI()

client = AsyncGroq(
    api_key=os.getenv("GROQ_API_KEY"),
    max_retries=0
)

MODEL = "openai/gpt-oss-120b"
BACKUP_MODEL = "openai/gpt-oss-20b"

RETRYABLE = (RateLimitError, APIConnectionError, APITimeoutError, InternalServerError)


class MyApi(BaseModel):
    message: str


class Extraction(BaseModel):
    order_id: str
    problem: str
    wants: str


def get_llm_client():
    return client


@retry(
    retry=retry_if_exception_type(RETRYABLE),
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=1, max=10),
    reraise=True
)
async def call_llm(llm, model, message):
    response = await llm.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": "Extract customer support information. Do not invent missing information."
            },
            {
                "role": "user",
                "content": message
            }
        ],
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "extraction",
                "schema": Extraction.model_json_schema()
            }
        }
    )
    return response.choices[0].message.content


async def call_with_backup(llm, message):
    try:
        return await call_llm(llm, MODEL, message)
    except RETRYABLE:
        return await call_llm(llm, BACKUP_MODEL, message)

    
@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/extract", response_model=Extraction)
async def extract(data: MyApi, llm=Depends(get_llm_client)):
    try:
        llm_output = await call_with_backup(llm, data.message)
        return Extraction.model_validate_json(llm_output)

    except RateLimitError:
        raise HTTPException(status_code=429, detail="LLM rate limit exceeded.")

    except APITimeoutError:
        raise HTTPException(status_code=504, detail="LLM request timed out.")

    except APIConnectionError:
        raise HTTPException(status_code=502, detail="Unable to connect to the LLM provider.")

    except (APIStatusError, ValidationError):
        raise HTTPException(status_code=502, detail="LLM provider returned an invalid response.")


@app.get("/stream")
async def stream(prompt: str, llm=Depends(get_llm_client)):
    llm_stream = await llm.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        stream=True
    )

    async def token_gen():
        async for i in llm_stream:
            text = i.choices[0].delta.content
            if text:
                yield text

    return StreamingResponse(token_gen(), media_type="text/plain")
