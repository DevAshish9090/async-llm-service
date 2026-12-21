# async-llm-service

A FastAPI service that reads a customer support message and returns structured data (order ID, problem, what the customer wants). It uses LLMs hosted on Groq.

## Features

- `/extract` returns JSON checked against a Pydantic model
- Retries temporary LLM failures up to 3 times with Tenacity
- Switches to a backup model if the main model keeps failing
- Returns clear 429, 502 and 504 errors on `/extract`
- `/stream` sends the LLM's answer piece by piece
- Tests use a fake LLM, so they make no real API calls

## Setup

You need [uv](https://docs.astral.sh/uv/getting-started/installation/) and a [Groq API key](https://console.groq.com/keys).

1. Clone the repo and install the dependencies:

   ```
   git clone https://github.com/DevAshish9090/async-llm-service.git
   cd async-llm-service
   uv sync
   ```

2. Create a file named `.env` in the project folder with your key:

   ```
   GROQ_API_KEY=your_key_here
   ```

3. Start the server:

   ```
   uv run uvicorn final_app:app --app-dir learning/day5_testing --reload
   ```

The API runs at http://127.0.0.1:8000. Interactive docs are at http://127.0.0.1:8000/docs.

## Try it

Keep the server running and use a second terminal.

### POST /extract

Windows PowerShell:

```powershell
'{"message": "My order 4521 arrived broken, I want a refund"}' | curl.exe -X POST http://127.0.0.1:8000/extract -H "Content-Type: application/json" -d "@-"
```

macOS, Linux, Git Bash:

```bash
curl -X POST http://127.0.0.1:8000/extract \
  -H "Content-Type: application/json" \
  -d '{"message": "My order 4521 arrived broken, I want a refund"}'
```

Example response (the LLM's wording can vary):

```json
{"order_id":"4521","problem":"arrived broken","wants":"refund"}
```

### GET /stream

Windows PowerShell:

```powershell
curl.exe -N "http://127.0.0.1:8000/stream?prompt=Explain+what+an+API+is+in+3+sentences"
```

macOS, Linux, Git Bash:

```bash
curl -N "http://127.0.0.1:8000/stream?prompt=Explain+what+an+API+is+in+3+sentences"
```

The answer appears as plain text, a few words at a time.

## Errors from /extract

| Status | Meaning |
|---|---|
| 422 | The request body is missing `message`, or it is not text |
| 429 | The LLM rate limit was hit, even after retries and the backup model |
| 502 | The LLM provider failed or returned invalid output |
| 504 | The LLM timed out |

`/stream` has no retries or backup model yet.

## Tests and linting

```
uv run pytest learning/day5_testing -v
uv run ruff check
uv run ruff format
```

The tests take about 10 seconds because the retry waits are real. They need `GROQ_API_KEY` in `.env`, but never use it to call Groq.

## Project structure

```
learning/
    day1_async/               async basics and httpx
    day2_pydantic_llm/        Pydantic and structured outputs
    day3_fastapi/             FastAPI and error handling
    day4_retries_streaming/   Tenacity retries and streaming
    day5_testing/             final_app.py (the service) and its tests
src/async_llm_service/        package setup and settings
```
