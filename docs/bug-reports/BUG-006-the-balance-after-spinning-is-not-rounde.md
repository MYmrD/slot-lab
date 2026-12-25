# BUG-006: The balance after Spinning is not rounded to having only 2 decimals

| | |
|---|---|
| **Status** | 🆕 New |
| **Area** | API |
| **Severity** | Major |
| **Requirement** | R4 |
| **Environment** | Slot Lab v1.4.2 · practice build (seeded bugs ON) · http://localhost:8000 · - · Windows 10 |
| **Request IDs** | `f4f04a51`, `4b1f642d` |

## Steps to reproduce
1. In Postman, use the Spin - random cheat, or Spin with ChromeDevTools open > Network > Check Response tab
2. Spin twice with bet 0.10
(This issue occurs with all bet amounts)
3. Spin 1 is correctly displaying two decimals for the Balance
4. Starting with Spin 2, the following order occurs:
  99.80000000000001
  99.70000000000002
  99.60000000000002
  99.50000000000003, and further on

## Expected
The balance always has a maximum of two decimals

## Actual
balance: 99.80000000000001 in the spin response

## Notes 
- The UI does round it, the issue is visible only in the API/Network response

## Server log
Lines from `logs/game.log` for the request IDs above (timestamps removed).
```text
INFO [req=f4f04a51] spin player=qa-tester round=r-000001 bet=0.1 reels=LEMON,LEMON,STAR win=0.0 balance=99.9
INFO [req=f4f04a51] POST /api/spin -> 200 (1 ms)
INFO [req=4b1f642d] spin player=qa-tester round=r-000002 bet=0.1 reels=CHERRY,LEMON,STAR win=0.0 balance=99.80000000000001
INFO [req=4b1f642d] POST /api/spin -> 200 (1 ms)
```

## Attachments
![B2.PNG](evidence/BUG-006/B2.PNG)

## History
- Reported
