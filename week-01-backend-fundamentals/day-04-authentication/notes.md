
# Day 4 – Authentication, JWT and Sessions

## 1. Authentication
Verifies the identity of a user.

## 2. Authorization
Determines what resources or actions an authenticated user can access.

## 3. Password Hashing
- Never store plain-text passwords.
- Use Argon2id or bcrypt.
- Hash passwords during registration.
- Verify passwords during login.
- Password hashes are not decrypted.

## 4. Sessions
- Actual session information is stored server-side.
- Browser generally stores the session ID in a cookie.
- Server uses the session ID to identify the user.

## 5. JWT (JSON Web Token)
JWT consists of three parts:
- Header
- Payload
- Signature

Important claims:
- sub: Subject (user identity)
- exp: Expiration timestamp

JWT is signed, not encrypted by default.

## 6. SECRET_KEY
- Used to sign JWTs.
- Used to verify JWT signatures.
- Must remain confidential.
- Must not be committed to GitHub.

## 7. FastAPI Dependency Injection
Depends() allows reusable functions to execute before an endpoint.

Example:
Depends(get_current_user)

It verifies the JWT and provides the authenticated user.

## 8. APIs Implemented

| Method | Endpoint | Purpose |
| POST | /register | Register user |
| POST | /login | Verify credentials and generate JWT |
| GET | /profile | Access protected profile |

## 9. Important Security Responses
- 200: Successful request
- 201: User created
- 400: Duplicate email
- 401: Invalid or missing authentication

## 10. Storage
- Python dictionary/list: Temporary storage.
- PostgreSQL: Persistent storage.

## Interview Questions
1. Authentication vs Authorization?
2. What is JWT?
3. Explain JWT's three parts.
4. What is SECRET_KEY?
5. What is the purpose of exp?
6. What is password hashing?
7. Sessions vs JWT?
8. What does Depends() do?
9. Why use Argon2id?.
10. What happens when an in-memory application restarts?
