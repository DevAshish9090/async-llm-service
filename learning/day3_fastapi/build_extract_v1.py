from fastapi import FastAPI ,HTTPException




from pydantic import BaseModel

import os
from dotenv import load_dotenv
from groq import AsyncGroq

from groq import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    RateLimitError,
    
)

load_dotenv()

client = AsyncGroq(
    api_key=os.getenv("GROQ_API_KEY")
)

MODEL = "openai/gpt-oss-120b"

class MyApi(BaseModel):     #Input
    message : str

class Extraction(BaseModel):   #for output 
    message: str
    customer_issue: str
    product: str
    priority: str
    customer_id: int | None = None
    
app = FastAPI()

@app.get("/health")
async def myhealth():
    return {"status": "Good"}

@app.post("/extract", response_model=Extraction)
async def extract(data: MyApi):
    try:
        response = await client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": "Extract customer support information. Do not invent missing information"},
                {"role": "user", "content": data.message}
            ],
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "extraction",
                    "schema": Extraction.model_json_schema(),
                },
            },
        )
        llm_output = response.choices[0].message.content
        return Extraction.model_validate_json(llm_output)

    except RateLimitError:
        raise HTTPException(
            status_code=429,
            detail="LLM rate limit exceeded. Please try again later."
        )

    except APITimeoutError:
        raise HTTPException(
            status_code=504,
            detail="LLM request timed out. Please try again."
        )

    except APIConnectionError:
        raise HTTPException(
            status_code=502,
            detail="Unable to connect to the LLM provider."
        )

    except (APIStatusError):
        raise HTTPException(
            status_code=502,
            detail="LLM provider returned an invalid response."
        )