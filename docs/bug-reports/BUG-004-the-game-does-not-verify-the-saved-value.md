# BUG-004: The game does not verify the saved value from Application > Local Storage > slotlab.bet

| | |
|---|---|
| **Status** | 🆕 New |
| **Area** | UI |
| **Severity** | Major |
| **Requirement** | R9 |
| **Environment** | Slot Lab v1.4.2 · practice build (seeded bugs ON) · http://localhost:8000 · Chrome, Opera · Windows 10 |
| **Request IDs** | `916d92b0` |

## Steps to reproduce
1. Have an invalid value set up for Application > Local Storage > slotlab.bet
2. Press F5 to refresh the page and verify the bet value in-game
3. Notice that the result from Step2 does not fall under the required values to be displayed
4. Click "Spin" and notice behaviour
5. (Tested with values: -5, test, (empty), 1,50, 0, 777, 7.777 - certain values display "NaN" in-game, others are rounded or displayed as is. Spinning results in a softlock for some)

## Expected
An invalid stored bet is ignored and the bet falls back to a valid value (e.g. 1.00), so the player can only ever see and spin a bet between 0.10 and 10.00 in steps of 0.10 (R2, R9)

## Actual
The game is not displaying a correct value for the bet value, when the value is corrupted/not correct


## Notes
- Local storage slotlab.bet Negative values are displayed as negative values in-game, spinning results in softlock. The game recovers after a page refresh 
- Local storage Text values are displayed as "NaN" in-game, spinning results in softlock. The game recovers after a page refresh
- Local storage Empty values are displayed as "NaN" in-game, spinning results in softlock. The game recovers after a page refresh
- Local storage - Having a different punctuation to signal decimals (e.g. 1,50) will result in the bet being rounded to value = 1 in-game, spinning will be based on the rounded value (result for bet 1 and payment x5 is 5)
- Local storage - Having 0 as the value will display the value as 0 in-game, spinning results in no reward (due to x0)
- Local storage Numerical value is higher than the allowed maximum bet (e.g. 777) are displayed as such, spinning results in a softlock (occurs even if the player has enough money balance, however this needs to be retested when BUG-001 is fixed, to verify whether the bet will be validated in fact) 
- Local storage Numerical value has more decimals than expected (e.g. 7.777), displayed rounded to 7.78. Spinning does reward the player with the correct xmultiplier. Clicking + and - to increase the bet does not default the bet amount to a valid value, incrementing by +-0.10


## Server log
Lines from `logs/game.log` for the request IDs above (timestamps removed).
```text
INFO [req=916d92b0] spin player=guest-9195 round=r-000016 bet=7.777 reels=STAR,LEMON,BELL win=0.0 balance=98.54300000000002
INFO [req=916d92b0] POST /api/spin -> 200 (2 ms)
```

## Attachments
![b7--5.png](evidence/BUG-004/b7--5.png)
![b7-test.png](evidence/BUG-004/b7-test.png)
![b7-empty.png](evidence/BUG-004/b7-empty.png)
![b7-1,50.png](evidence/BUG-004/b7-1,50.png)
![b7-0.png](evidence/BUG-004/b7-0.png)
![b7-777.png](evidence/BUG-004/b7-777.png)
![b7-7.777.png](evidence/BUG-004/b7-7.777.png)

## History
- Reported
