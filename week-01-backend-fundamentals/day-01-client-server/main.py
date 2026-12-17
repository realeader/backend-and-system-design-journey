from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def home():
    return {
        "message": "Welcome to my backend server"
    }

@app.get("/users")
def get_users():
    return {
        "users": [
            {"id": 1, "name": "Mukund"},
            {"id": 2, "name": "Rahul"}
        ]
    }

@app.get("/products/{product_id}")
def get_product(product_id: int):
    return {
        "product_id": product_id,
        "name": "Laptop",
        "price": 55000
    }
