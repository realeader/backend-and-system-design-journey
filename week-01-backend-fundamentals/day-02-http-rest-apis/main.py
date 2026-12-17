
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

app = FastAPI()

# Temporary in-memory database
users = [
    {"id": 1, "name": "Mukund", "email": "mukund@example.com"},
    {"id": 2, "name": "Rahul", "email": "rahul@example.com"}
]

# Request data validation
class User(BaseModel):
    name: str
    email: str


# GET: Retrieve all users
@app.get("/users")
def get_users():
    return users


# GET: Retrieve one user
@app.get("/users/{user_id}")
def get_user(user_id: int):
    for user in users:
        if user["id"] == user_id:
            return user

    raise HTTPException(
        status_code=404,
        detail="User not found"
    )


# POST: Create a user
@app.post("/users", status_code=status.HTTP_201_CREATED)
def create_user(user: User):
    new_user = {
        "id": max([u["id"] for u in users], default=0) + 1,
        **user.model_dump()
    }

    users.append(new_user)
    return new_user


# PUT: Replace user details
@app.put("/users/{user_id}")
def update_user(user_id: int, user: User):
    for existing_user in users:
        if existing_user["id"] == user_id:
            existing_user.update(user.model_dump())
            return existing_user

    raise HTTPException(status_code=404, detail="User not found")


# DELETE: Delete a user
@app.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int):
    for index, user in enumerate(users):
        if user["id"] == user_id:
            users.pop(index)
            return

    raise HTTPException(status_code=404, detail="User not found")


# GET: Filter users by name
@app.get("/search")
def search_users(name: str):
    return [
        user for user in users
        if name.lower() in user["name"].lower()
    ]
