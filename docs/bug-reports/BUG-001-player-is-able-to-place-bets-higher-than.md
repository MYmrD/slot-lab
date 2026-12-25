# BUG-001: Player is able to place bets higher than the designed maximum value

| | |
|---|---|
| **Status** | 🆕 New |
| **Area** | UI |
| **Severity** | Major |
| **Requirement** | R2 |
| **Environment** | Slot Lab v1.4.2 · practice build (seeded bugs ON) · http://localhost:8000 · Chrome, Opera · Windows 10 |
| **Request IDs** | `fe864928` |

## Steps to reproduce
1. Click/Hold the "+" sign to increase the bet until it reaches 10.10 or above
2. Notice that the player is able to increase the bet higher than 10
3. Additionally, clicking "Spin" on 10.10+ bets results in a softlock
4. Spinning with a bet higher than the available balance also results in the same softlock

## Expected
Player can place a bet of maximum value = 10

## Actual
The game lets the player choose bets above 10. The server rejects the spin (400), which results in a softlock and spin symbols no longer appearing

## Notes
- Please note that the issue can also be reproduced when attempting to bet higher than the available balance
    - Being able to bet higher than the available balance is tracked separately in BUG-002
- Please note that the player is able to continue playing only after a page refresh 
- No money is deducted from the account during this spin scenario
- Console error: TypeError: Cannot read properties of undefined (reading 'forEach') 


## Server log
Lines from `logs/game.log` for the request IDs above (timestamps removed).
```text
WARNING [req=fe864928] spin rejected player=guest-2541 bet=10.1 reason=Bet must not exceed 10.00
INFO [req=fe864928] POST /api/spin -> 400 (1 ms)
```

## Attachments
![b6a.png](evidence/BUG-001/b6a.png)

## History
- Reported
