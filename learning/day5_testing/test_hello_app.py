from fastapi.testclient import TestClient
from hello_app import app

client = TestClient(app)

def test_hello():
    response = client.get("/hello")
    assert response.status_code == 200 # whether your API returned HTTP status code 200
    assert response.json() == {"response": "Hello there!"}


    # pytest -v