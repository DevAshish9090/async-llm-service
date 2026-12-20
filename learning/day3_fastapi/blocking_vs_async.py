# FASTAPI with Async and await 

import asyncio
import time

from fastapi import FastAPI

app = FastAPI()

@app.get("/bad")
async def bad():
    time.sleep(3)           #BLOCKS the event loop for 3 seconds. No other async route can run during this time.
    return {"route": "bad"}


@app.get("/good")          # with await 
async def good():
    await asyncio.sleep(3)  # NON-BLOCKING wait. Frees the event loop to handle other requests while waiting.
    return {"route": "good"}

@app.get("/normal")
def normal():
    return {"route": "normal"}


@app.get("/health")
async def health():
    return {"status": "ok"}