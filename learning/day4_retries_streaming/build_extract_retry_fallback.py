import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ValidationError

from groq import AsyncGroq,RateLimitError,InternalServerError,APITimeoutError,APIConnectionError,APIStatusError

from tenacity import (
    retry,
    stop_after_attempt,
    wait_random_exponential,
    retry_if_exception,
)
load_dotenv()

PRIMARY_MODEL = "openai/gpt-oss-120b"
BACKUP_MODEL = "openai/gpt-oss-20b"

REQUEST_TIMEOUT = 20.0

app = FastAPI()

client = AsyncGroq(
    api_key=os.getenv("GROQ_API_KEY"),
    timeout=REQUEST_TIMEOUT,
    max_retries=0
)


class MyApi(BaseModel):
    message: str


class Extraction(BaseModel):
    message: str

#error contains the error type 
def retryable_error(error: Exception): #determines whether an exception deserves another attempt

    #Timeout error
    if isinstance(error, APITimeoutError): #isinstance() checks whether an object belongs to a particular class (or its subclass).
        return True

    # Connection error
    if isinstance(error, APIConnectionError):  
        return True

    #Rate limit error (429)
    if isinstance(error, RateLimitError):
        return True

    # Server errors (5 something)
    if isinstance(error, InternalServerError):
        return True

    #Other HTTP status errors
    if isinstance(error, APIStatusError):

        return (
            error.status_code == 429
            or error.status_code == 408
            or 500 <= error.status_code < 600
        )

    #Anything else: dont retry
    return False


@retry(
    retry=retry_if_exception(retryable_error),
    stop=stop_after_attempt(3),
    wait=wait_random_exponential(
        multiplier=1,
        max=10
    ),
    reraise=True
)
async def call_llm(model: str, messages: list):

    print(f"Calling model: {model}")

    response = await client.chat.completions.create(
        model=model,
        messages=messages,
        timeout=REQUEST_TIMEOUT,
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "Extraction",
                "schema": Extraction.model_json_schema(),
                "strict": True
            }
        }
    )

    return response

async def generate_response(messages: list):

    try:

        response = await call_llm(
            PRIMARY_MODEL,
            messages
        )

        return response, PRIMARY_MODEL

    except Exception as error:

        #Dont use fallback for permanent errors
        if not retryable_error(error):
            raise

        print(
            f"Primary failed. Switching to backup: {BACKUP_MODEL}"
        )

        response = await call_llm(
            BACKUP_MODEL,
            messages
        )

        return response, BACKUP_MODEL


@app.get("/health")
async def health():

    return {"status": "healthy"}


@app.post("/extract")
async def extract(data: MyApi):

    messages = [
        {
            "role": "user",
            "content": data.message
        }
    ]

    try:

        response, used_model = await generate_response(messages)

        content = response.choices[0].message.content

        result = Extraction.model_validate_json(content)

        return {
            "result": result,
            "model": used_model
        }

    except RateLimitError:

        raise HTTPException(
            status_code=429,
            detail="LLM rate limit exceeded"
        )

    except APITimeoutError:

        raise HTTPException(
            status_code=504,
            detail="LLM request timed out"
        )

    except APIConnectionError:

        raise HTTPException(
            status_code=503,
            detail="Unable to connect to LLM provider"
        )

    except APIStatusError:

        raise HTTPException(
            status_code=502,
            detail="LLM provider returned an error"
        )

    except ValidationError:

        raise HTTPException(
            status_code=502,
            detail="LLM returned invalid structured output"
        )

    except Exception:

        print("Unexpected extraction error")

        raise HTTPException(
            status_code=500,
            detail="Internal server error"
        )