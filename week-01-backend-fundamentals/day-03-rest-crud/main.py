
from fastapi import FastAPI, HTTPException, status, Response
from pydantic import BaseModel
from typing import Optional

app = FastAPI(title="User Management API")

# Request models
class UserCreate(BaseModel):
    name: str
    email: str                                                   
                     
class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None


# Temporary in-memory storage
users = {}
next_id = 1


# CREATE
@app.post("/api/v1/users", status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate):
    global next_id

    new_user = {
        "id": next_id,
        **user.model_dump()
    }

    users[next_id] = new_user
    next_id += 1

    return new_user


# READ ALL WITH PAGINATION
@app.get("/api/v1/users")
def get_users(skip: int = 0, limit: int = 10):
    if skip < 0 or limit < 1 or limit > 100:
        raise HTTPException(
            status_code=400,
            detail="Invalid pagination parameters"
        )

    all_users = list(users.values())
    return all_users[skip:skip + limit]


# READ ONE
@app.get("/api/v1/users/{user_id}")
def get_user(user_id: int):
    user = users.get(user_id)

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return user


# FULL UPDATE
@app.put("/api/v1/users/{user_id}")
def update_user(user_id: int, user: UserCreate):
    if user_id not in users:
        raise HTTPException(status_code=404, detail="User not found")

    users[user_id] = {
        "id": user_id,
        **user.model_dump()
    }

    return users[user_id]


# PARTIAL UPDATE
@app.patch("/api/v1/users/{user_id}")
def partial_update_user(user_id: int, user: UserUpdate):
    if user_id not in users:
        raise HTTPException(status_code=404, detail="User not found")

    update_data = user.model_dump(exclude_unset=True)
    users[user_id].update(update_data)

    return users[user_id]


# DELETE
@app.delete(
    "/api/v1/users/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_user(user_id: int):
    if user_id not in users:
        raise HTTPException(status_code=404, detail="User not found")

    del users[user_id]
    return Response(status_code=status.HTTP_204_NO_CONTENT)
