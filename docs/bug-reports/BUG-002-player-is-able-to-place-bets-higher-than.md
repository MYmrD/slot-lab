# BUG-002: Player is able to place bets higher than the available balance

| | |
|---|---|
| **Status** | 🆕 New |
| **Area** | UI |
| **Severity** | Major |
| **Requirement** | R9 |
| **Environment** | Slot Lab v1.4.2 · practice build (seeded bugs ON) · http://localhost:8000 · Chrome, Opera · Windows 10 |
| **Request IDs** | `06163d4a` |

## Steps to reproduce
1. Prerequisite: Have a very low balance (e.g. 1.10)
2. Bet higher than the current balance (e.g. 2.90)
3. Click the "Spin" button
4. Notice that the player is allowed to bet higher than their available balance
5. Additionally, doing so results in a softlock

## Expected
The game shows a clear 'Insufficient funds' message, and the game stays playable, as per R9

## Actual
Players can choose a bet higher than their current balance amount. The server rejects the spin (400), no message is shown and the game softlocks

## Server log
Lines from `logs/game.log` for the request IDs above (timestamps removed).
```text
WARNING [req=06163d4a] spin rejected player=guest-5331 bet=2.9 reason=Insufficient funds
INFO [req=06163d4a] POST /api/spin -> 400 (1 ms)
```

## Attachments
![b6b.png](evidence/BUG-002/b6b.png)

## History
- Reported
