# FastAPI Testing

from fastapi import FastAPI

app = FastAPI()

@app.get("/hello")
async def greet():
    return {"response": "Hello there!"}

