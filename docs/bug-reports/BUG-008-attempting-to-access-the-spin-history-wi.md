# BUG-008: Attempting to access the spin History without an API token or with an Invalid token results in Error 500

| | |
|---|---|
| **Status** | 🆕 New |
| **Area** | API |
| **Severity** | Major |
| **Requirement** | R7 |
| **Environment** | Slot Lab v1.4.2 · practice build (seeded bugs ON) · http://localhost:8000 · - · Windows 10 |
| **Request IDs** | `9246524e`, `a89550ff` |

## Steps to reproduce
1. Prerequisites: Postman collection
2. Using the "History with invalid token -> 401" request, notice that the reported error is 500 - Internal Server Error
3. Using the "History with invalid token -> 401 (No Auth)" request, notice that the reported error is 500 - Internal Server Error
Additionally, this can be checked by pasting "await fetch("/api/history").then(r => r.status)" into Chrome DevTools' Console

## Expected
Spin History verifies the token before proceeding. A missing or invalid token returns status code 401

## Actual
The spin History does not verify the token before a request is fulfilled, so the server crashes and returns status code 500

## Server log
Lines from `logs/game.log` for the request IDs above (timestamps removed).
```text
ERROR [req=9246524e] unhandled error on GET /api/history
  ... (traceback shortened)
  File "/app/app/main.py", line 186, in history
    session = store.SESSIONS[(authorization or "").removeprefix("Bearer ")]
KeyError: ''
INFO [req=9246524e] GET /api/history -> 500 (3 ms)
ERROR [req=a89550ff] unhandled error on GET /api/history
  ... (traceback shortened)
  File "/app/app/main.py", line 186, in history
    session = store.SESSIONS[(authorization or "").removeprefix("Bearer ")]
KeyError: 'not-a-real-token'
INFO [req=a89550ff] GET /api/history -> 500 (4 ms)
```

## Attachments
![b4a.png](evidence/BUG-008/b4a.png)
![b4b.png](evidence/BUG-008/b4b.png)

## History
- Reported
