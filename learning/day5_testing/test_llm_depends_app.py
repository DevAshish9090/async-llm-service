# dependency override (faking the real fn in the last file)
from fastapi.testclient import TestClient
from llm_depends_app import app, get_llm_response   #from last file 

client = TestClient(app)


# Fake LLM function
async def fake_llm_response():
    return "This is a fake response from testing."


def test_extract():
    #Override the real Groq dependency
    app.dependency_overrides[get_llm_response] = fake_llm_response
    response = client.get("/extract")

    assert response.status_code == 200   #to chk T or F

    assert response.json() == {
        "result": "This is a fake response from testing."
    }

    #Remove override
    app.dependency_overrides.clear()