from unittest.mock import AsyncMock, Mock

from fastapi.testclient import TestClient
from groq import APITimeoutError, RateLimitError

from async_llm_service.main import BACKUP_MODEL, MODEL, app, get_llm_client

client = TestClient(app)

fake_llm = AsyncMock()


def get_fake_client():
    return fake_llm


app.dependency_overrides[get_llm_client] = get_fake_client


def fake_response(text):
    response = Mock()
    response.choices = [Mock()]
    response.choices[0].message.content = text
    return response


async def fake_stream():
    for i in ["Hello", " from", " stream"]:
        chunk = Mock()
        chunk.choices = [Mock()]
        chunk.choices[0].delta.content = i
        yield chunk


good_response = fake_response('{"order_id": "4521", "problem": "broken", "wants": "refund"}')
rate_limit_error = RateLimitError("fake 429", response=Mock(), body=None)
timeout_error = APITimeoutError(request=Mock())


#Test1: Successful response
def test_extract_success():
    fake_llm.chat.completions.create = AsyncMock(return_value=good_response)
    response = client.post("/extract", json={"message": "order 4521 is broken"})
    assert response.status_code == 200
    assert response.json() == {"order_id": "4521", "problem": "broken", "wants": "refund"}


#Test2: No input (422)
def test_extract_no_input():
    response = client.post("/extract", json={})
    assert response.status_code == 422


#Test3: Wrong type (422)
def test_extract_wrong_type():
    response = client.post("/extract", json={"message": 123})
    assert response.status_code == 422


#Test4: 429 first, then success on retry
def test_extract_retry():
    fake_create = AsyncMock(side_effect=[rate_limit_error, good_response])
    fake_llm.chat.completions.create = fake_create
    response = client.post("/extract", json={"message": "order 4521 is broken"})
    assert response.status_code == 200
    assert fake_create.await_count == 2
    assert fake_create.await_args.kwargs["model"] == MODEL


#Test5: Timeout (504)
def test_extract_timeout():
    fake_llm.chat.completions.create = AsyncMock(side_effect=timeout_error)
    response = client.post("/extract", json={"message": "order 4521 is broken"})
    assert response.status_code == 504


#Test6: If main model fails 3 times, backup model answers
def test_extract_backup_model():
    fake_create = AsyncMock(
        side_effect=[rate_limit_error, rate_limit_error, rate_limit_error, good_response]
    )
    fake_llm.chat.completions.create = fake_create
    response = client.post("/extract", json={"message": "order 4521 is broken"})
    assert response.status_code == 200
    assert fake_create.await_count == 4
    assert fake_create.await_args.kwargs["model"] == BACKUP_MODEL


#Test7: LLM returns bad output (502)
def test_extract_bad_output():
    fake_llm.chat.completions.create = AsyncMock(return_value=fake_response("not json"))
    response = client.post("/extract", json={"message": "order 4521 is broken"})
    assert response.status_code == 502


#Test8: Stream returns chunks
def test_stream():
    fake_llm.chat.completions.create = AsyncMock(return_value=fake_stream())
    response = client.get("/stream", params={"prompt": "hi"})
    assert response.status_code == 200
    assert response.text == "Hello from stream"
