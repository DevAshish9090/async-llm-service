# FastAPI dependency_overrides

# this is just an example of how real api response it sent 
# in the next file test_llm_depends_app.py We will do fake one which is dependency override 

from fastapi import FastAPI, Depends
from groq import AsyncGroq
from dotenv import load_dotenv
import os

load_dotenv()

app = FastAPI()

client = AsyncGroq(
    api_key=os.getenv("GROQ_API_KEY")
)

# REAL API RESPONSE 
async def get_llm_response():

    response = await client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "user",
                "content": "Explain what FastAPI is in one sentence."
            }
        ]
    )

    return response.choices[0].message.content


@app.get("/extract")
async def extract(result=Depends(get_llm_response)):
    return {"result": result}