# Day 02 – HTTP Fundamentals and REST APIs

## 1. What is HTTP?
HTTP (Hypertext Transfer Protocol) is an application-layer protocol used for communication between clients and servers.

## 2. HTTP Methods
- GET – Retrieve resources.
- POST – Create resources.
- PUT – Replace an existing resource.
- PATCH – Partially update a resource.
- DELETE – Delete a resource.

## 3. PUT vs PATCH
- PUT replaces the complete resource representation.
- PATCH modifies selected fields of a resource.

## 4. HTTP Headers
Headers provide additional information about HTTP requests and responses.

Examples:
- Content-Type
- Authorization
- Accept
- User-Agent

## 5. Path vs Query Parameters
- Path parameter identifies a specific resource. Example: `/users/10`
- Query parameter filters or modifies results. Example: `/users?active=true`

## 6. HTTP Status Codes
- 200 – OK
- 201 – Created
- 204 – No Content
- 400 – Bad Request
- 401 – Unauthorized
- 403 – Forbidden
- 404 – Not Found
- 500 – Internal Server Error

## 7. Safe and Idempotent Methods
- Safe: Does not intend to modify resource state.
- Idempotent: Repeating a request has the same intended effect on resource state.

## 8. Practical Implementation
Implemented CRUD endpoints using FastAPI and tested them using Swagger UI (`/docs`).