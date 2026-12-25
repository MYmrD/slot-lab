# BUG-005: Bet = 0 returns response code 200, instead of status code 400

| | |
|---|---|
| **Status** | 🆕 New |
| **Area** | API |
| **Severity** | Major |
| **Requirement** | R2 |
| **Environment** | Slot Lab v1.4.2 · practice build (seeded bugs ON) · http://localhost:8000 · - · Windows 10 |
| **Request IDs** | `b8f4f06c` |

## Steps to reproduce
1. Within Application > LocalStorage, set the slotlab.bet to 0
2. Press F5 to refresh the page
3. Click the "Spin" button in-game
4. Navigate to Network, click the spin request > Headers tab and check the status code
Additionally, this can be checked in Postman with the "Bet zero -> 400" request

## Expected
A bet that is of value 0 (lower than the minimum 0.10) returns status code 400

## Actual
Betting with the value = 0 returns status code 200, and the spin is played

## Server log
Lines from `logs/game.log` for the request IDs above (timestamps removed).
```text
INFO [req=b8f4f06c] spin player=guest-4435 round=r-000008 bet=0.0 reels=SEVEN,LEMON,CHERRY win=0.0 balance=100.0
INFO [req=b8f4f06c] POST /api/spin -> 200 (1 ms)
```

## Attachments
![Bet0-Code200received.PNG](evidence/BUG-005/Bet0-Code200received.PNG)

## History
- Reported
