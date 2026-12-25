# 🙈 Seeded bugs (spoilers!)

**Hunt first, peek later.** The practice build (`SLOTLAB_SEEDED_BUGS=1`, the default) has **7 seeded defects**, and `practice-logs/` hides an incident.
The fixed build (`SLOTLAB_SEEDED_BUGS=0`) has none, so every test should pass there.

<details><summary>Hints only (no answers)</summary>

| # | Area | Hint | Best tool |
|---|------|------|-----------|
| B1 | API | Test the **boundaries** of the bet. All of them. | Postman |
| B2 | API | Money and decimals. Spin small bets many times and look at the **raw** JSON. | Postman / pytest |
| B3 | API | The spec says something about `requestId`. Send the same one twice. | Postman |
| B4 | API | Call every endpoint with a bad token. Do they all answer the same way? | Postman + logs |
| B5 | API | Compare `/api/paytable` with what a forced win actually pays. | Postman / pytest |
| B6 | UI | How high can the bet go in the UI? Then press SPIN. Watch the Console and Network tabs. | DevTools |
| B7 | UI | The bet is remembered between visits. Where? What if that value is weird? | DevTools → Application |

</details>

---

## The answers

### B1: a bet of 0 is accepted (breaks R2)
- `{"bet": 0}` → `200`: a round is played for free.
- `0.05` *is* rejected. The check only misses the exact boundary `0`, which is why boundary values matter.
- **Why it matters:** free rounds pollute history and statistics. A bonus feature triggered on a 0 bet would be a big deal.
- **Severity:** Major

### B2: the balance isn't rounded to 2 decimals (R4)
- 100 − 0.10 − 0.10 − 0.10 → `99.70000000000002` in the API.
- The **UI hides it** (`toFixed(2)` shows `99.70`), so you only see it in **DevTools → Network → Response** or in Postman.
- **Cause:** floats used for money. Real systems use integer cents or decimal types.
- **Severity:** Major (money accuracy, reconciliation)

### B3: a duplicate `requestId` is charged twice (R6)
- The same `requestId` sent twice → two different `roundId`s, and the bet is taken twice.
- Players double-tap and networks retry, so this has to be idempotent.
- **Severity:** Critical (players lose money)

### B4: `/api/history` with a bad or missing token → 500 (R7)
- `/api/balance` correctly says `401`. `/api/history` crashes with `500`.
- `logs/game.log` shows a `KeyError` traceback: `Select-String KeyError logs\game.log` or `grep -A 5 unhandled logs/game.log`.
- Bonus: an **expired** session can still read the history (there's no expiry check).
- **Severity:** Major

### B5: 3 × BELL pays 20× but the paytable says 25× (R5)
- `GET /api/paytable` → `"BELL": 25`. A forced `BELL,BELL,BELL` with bet 1.00 → `win: 20.0`.
- **Severity:** Critical. In iGaming, paying differently from the published paytable is a **regulatory** issue (and it changes the RTP).

### B6: the UI allows bets above the max, then the game freezes (R9)
- The `+` button goes up to **20.00** (the API max is 10.00).
- SPIN → `400 "Bet must not exceed 10.00"` → the page doesn't handle it.
  Console: `Uncaught (in promise) TypeError: Cannot read properties of undefined (reading 'forEach')`
- The SPIN button stays on **"..."** forever, with no message for the player. Only a reload helps.
- The same freeze happens for *any* rejected spin (insufficient funds, expired session).
- **Severity:** Major

### B7: a bad remembered bet shows "NaN" (R9)
- DevTools → Application → Local Storage → set `slotlab.bet` to `abc` → reload → the bet shows **NaN**.
- SPIN sends `"bet": null` → `422`, then the same freeze as B6.
- **Severity:** Minor (needs a corrupted value), but it shows missing input validation.

---

## 🕵️ The incident log (`practice-logs/incident-1980-01-01.log`)

Support ticket: *"Player p1027 says a big win around 21:07 was never paid."*

| Question | Answer |
|---|---|
| Total lines | 887 |
| How many `ERROR` lines? | 14 (7 × `wallet credit failed`, 7 × `unhandled error`) |
| How many requests returned 500? | 7 |
| The ticket round | `r-004821`: p1027, bet 2.5, `SEVEN,SEVEN,SEVEN`, win 250.0. **Wallet credit failed (timeout)** at 21:07:37, request `bdb025ff` |
| Incident window | wallet latency warnings from **21:14:10** to **21:18:56**. Failures from 21:14:19 to 21:17:58 |
| Root cause | `wallet-service:7000` timing out (`TimeoutError`, 5 s), so wins were **not credited** |
| Players not paid | p1027 (250.0), p1035 (50.0), p1025 (5.0), p1026 (5.0), p1009 (2.5), p1015 (25.0), p1005 (1.0) |
| Noise (not the bug) | 9 × `insufficient funds` warnings: normal player behaviour |

```bash
grep -c " ERROR " incident-1980-01-01.log
grep "r-004821" incident-1980-01-01.log
grep "wallet credit failed" incident-1980-01-01.log | awk '{print $2, $8, $9, $10}'   # time, player, round, amount
grep -A 4 "unhandled" incident-1980-01-01.log | head -20
```

```powershell
(Select-String " ERROR " incident-1980-01-01.log).Count
Select-String "r-004821" incident-1980-01-01.log
Select-String "wallet credit failed" incident-1980-01-01.log
Select-String "unhandled" incident-1980-01-01.log -Context 0,4
```
