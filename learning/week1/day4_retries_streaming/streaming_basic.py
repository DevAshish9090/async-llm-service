from fastapi import FastAPI
from fastapi.responses import StreamingResponse
import time

app = FastAPI()

def generate_data():
    yield "Hello "
    time.sleep(1)

    yield "How "
    time.sleep(1)

    yield "are "
    time.sleep(1)

    yield "you?"

@app.get("/stream")
def stream_data():

    return StreamingResponse(
        generate_data(),
        media_type="text/plain"
    )

#uvicorn streaming_basic:app --reload
# curl.exe -N http://127.0.0.1:8000/stream