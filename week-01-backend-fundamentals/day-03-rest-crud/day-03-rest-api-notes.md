# Day 3 Notes -- REST APIs, JSON, CRUD & Pagination

**Roadmap:** Week 1 -- Backend Foundations\
**Status:** Completed

## 1. What is an API?

API stands for **Application Programming Interface**. It allows two
software applications to communicate with each other.

Example: when you open a shopping application: 1. The frontend requests
product information. 2. The backend receives the request. 3. The backend
processes the request. 4. The backend returns product data. 5. The
frontend displays the products.

## 2. What is REST?

REST stands for **Representational State Transfer**. It is an
architectural style used to design APIs.

Important REST principles: - **Client-server architecture:** frontend
and backend have separate responsibilities. - **Statelessness:** each
request contains the information needed to process it. -
**Resource-based:** APIs expose resources such as users, products and
orders. - **Uniform interface:** consistent ways to access and
manipulate resources. - **Cacheability:** responses can indicate whether
they may be cached.

## 3. What is an endpoint?

An endpoint is a specific URL through which a client accesses a resource
or performs an operation.

``` http
GET    /api/v1/users
GET    /api/v1/users/101
POST   /api/v1/users
PUT    /api/v1/users/101
DELETE /api/v1/users/101
```

-   `/api/v1` represents the API version.
-   `/users` represents the resource.
-   `/101` identifies a particular user.

## 4. HTTP methods and CRUD

CRUD represents four basic data operations.

  CRUD     HTTP method   Purpose
  -------- ------------- ----------------------------
  Create   POST          Create a new record
  Read     GET           Retrieve records
  Update   PUT           Replace an existing record
  Update   PATCH         Partially modify a record
  Delete   DELETE        Remove a record

### PUT vs PATCH

-   **PUT:** sends the complete updated representation of a resource.
-   **PATCH:** sends only the fields that need modification.

Existing user:

``` json
{
  "name": "Mukund",
  "email": "mukund@gmail.com"
}
```

PATCH request:

``` json
{
  "name": "Mukund Yadav"
}
```

Only the name changes; the email remains unchanged.

## 5. What is JSON?

JSON stands for **JavaScript Object Notation**. It is a lightweight
data-interchange format used to exchange information between
applications.

Example:

``` json
{
  "id": 101,
  "name": "Mukund",
  "email": "mukund@gmail.com",
  "active": true
}
```

Common JSON data types: - String - Number - Boolean - Array - Object -
Null

## 6. What is pagination?

Pagination means dividing a large dataset into smaller portions instead
of returning everything at once.

Suppose your database contains 10,000 users. Returning all 10,000
records in one API response can consume unnecessary bandwidth and
memory.

``` http
GET /api/v1/users?skip=0&limit=10
GET /api/v1/users?skip=10&limit=10
GET /api/v1/users?skip=20&limit=10
```

  Parameter   Meaning
  ----------- ------------------------------------
  `skip`      Number of records to skip
  `limit`     Maximum number of records returned

Cursor-based pagination is another technique that we'll explore when
studying databases and scalability.

## 7. HTTP status codes

  Status code   Meaning
  ------------- ---------------------------------------------------
  200           OK -- Request successful
  201           Created -- Resource created
  204           No Content -- Successful response without a body
  400           Bad Request -- Invalid request
  401           Unauthorized -- Authentication required or failed
  403           Forbidden -- Access not permitted
  404           Not Found -- Resource doesn't exist
  500           Internal Server Error

## 8. Important FastAPI concepts from Day 3

  Code              Purpose
  ----------------- ---------------------------------------
  `FastAPI()`       Creates the application
  `@app.get()`      Defines a GET endpoint
  `@app.post()`     Defines a POST endpoint
  `@app.put()`      Defines a PUT endpoint
  `@app.patch()`    Defines a PATCH endpoint
  `@app.delete()`   Defines a DELETE endpoint
  `BaseModel`       Defines and validates request data
  `HTTPException`   Raises an HTTP error
  `Optional`        Allows a field to be absent or `None`
  `Response`        Controls the HTTP response

You don't need to memorize all the implementation details yet. We'll
revisit them.

## 9. What happens when an API request arrives?

1.  **Client:** Postman, browser or frontend sends a request.
2.  **HTTP request:** contains a method, URL, headers and sometimes a
    body.
3.  **FastAPI:** matches the request to a route and validates the input.
4.  **Business logic:** processes the requested operation.
5.  **HTTP response:** returns a status code and, where applicable,
    response data.

## 10. Interview revision questions

Try answering these without looking at the notes.

1.  What is REST, and why do we use it?
2.  What is the difference between REST and an API?
3.  What is the difference between PUT and PATCH?
4.  Why are REST APIs stateless?
5.  What is JSON, and why is it used?
6.  What is pagination? Why do we need it?
7.  What is the difference between path parameters and query parameters?
8.  What happens when a client sends invalid data to FastAPI?

## 11. GitHub commit

Save this file as:

`week-01-backend-fundamentals/day-03-rest-crud/concepts.md`

Suggested commands:

``` bash
git add .
git commit -m "Day 03: REST API and CRUD implementation"
git push origin main
```

## Next: Day 4

**Authentication, JWT, Sessions and Authorization**

We'll understand how applications identify users, verify credentials and
control access to protected endpoints.
