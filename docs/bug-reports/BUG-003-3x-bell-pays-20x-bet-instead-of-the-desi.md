# BUG-003: 3x BELL pays 20x bet instead of the designed 25x

| | |
|---|---|
| **Status** | 🆕 New |
| **Area** | API |
| **Severity** | Critical |
| **Requirement** | R5 |
| **Environment** | Slot Lab v1.4.2 · practice build (seeded bugs ON) · http://localhost:8000 · - · Windows 10 |
| **Request IDs** | `2ad62c33` |

## Steps to reproduce
1. Spin a bet having a specific value (e.g. 2.90) with BELL BELL BELL (open the game with `/?debug=1` > Debug tools > Force next outcome)
2. Notice that the paid amount is lower than required

## Expected
Player receives the correct amount: the paytable (`GET /api/paytable`) says BELL = 25× bet (e.g. for bet 2.90 = win 72.50)

## Actual
Player receives less than expected (e.g. for bet 2.90 = receives 58.00, which is 20× bet)

## Server log
Lines from `logs/game.log` for the request IDs above (timestamps removed).
```text
INFO [req=2ad62c33] spin player=guest-1154 round=r-000013 bet=2.9 reels=BELL,BELL,BELL win=58.0 balance=210.2
INFO [req=2ad62c33] POST /api/spin -> 200 (2 ms)
```

## Attachments
![b5.png](evidence/BUG-003/b5.png)

## History
- Reported
