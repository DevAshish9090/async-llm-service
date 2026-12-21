# FASTAPI ERROR HANDLING 


from fastapi import FastAPI, HTTPException
from pydantic import BaseModel


class Mine(BaseModel):
    name: str

app = FastAPI()

@app.get("/user")
def get_user(user_id : int):

    if user_id > 10:
        raise HTTPException(
            status_code=404,
            detail="User Number exceeded"
        )
    return {"user": "Valid"}

# http://localhost:8000/user?user_id=5