# BUG-007: Server does not detect a request that is duplicated, the player being charged twice

| | |
|---|---|
| **Status** | 🆕 New |
| **Area** | API |
| **Severity** | Critical |
| **Requirement** | R6 |
| **Environment** | Slot Lab v1.4.2 · practice build (seeded bugs ON) · http://localhost:8000 · - · Windows 10 |
| **Request IDs** | `be6dfbe3`, `e2934828` |

## Steps to reproduce
1. Using the Postman requests "Spin with requestId (1st)" and "Spin with SAME requestId (2nd)", right after each other:
2. Notice that the reported roundId is of a higher value in the second request, compared to the one from the 1st spin
3. Notice that the balance has also changed in the 2nd request, indicating that the player was charged
 Additionally, can also check the steps by: 
 In Chrome DevTools' Console type: crypto.randomUUID = () => "my-fixed-id-123"
 Spin twice and compare the roundId and the balance values between the two spin requests

## Expected
Requests with the same requestId return the same round (same roundId and balance), and the player is not charged for the retries coming after the first request

## Actual
The player is charged again for the second request with the same requestId, the roundId also being changed

## Server log
Lines from `logs/game.log` for the request IDs above (timestamps removed).
```text
INFO [req=be6dfbe3] spin player=qa-tester round=r-000035 bet=1.0 reels=CHERRY,CHERRY,LEMON win=2.0 balance=118.9
INFO [req=be6dfbe3] POST /api/spin -> 200 (1 ms)
INFO [req=e2934828] spin player=qa-tester round=r-000036 bet=1.0 reels=SEVEN,CHERRY,SEVEN win=0.0 balance=117.9
INFO [req=e2934828] POST /api/spin -> 200 (1 ms)
```

## Attachments
![B3-SameRequestTwice.PNG](evidence/BUG-007/B3-SameRequestTwice.PNG)

## History
- Reported
