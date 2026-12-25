# 📜 Requirements

Test against **this page**, not against the code. Every bug report should name the requirement it breaks.

| # | Requirement |
|---|---|
| R1 | A new session starts with **100.00 EUR**. Only EUR is accepted. |
| R2 | Bet: **min 0.10, max 10.00**, step 0.10. Anything outside that → `400`. A bet that isn't a number → `422`. |
| R3 | A bet bigger than the balance → `400 Insufficient funds`. |
| R4 | After a spin: `balance = old balance − bet + win`, always with **max 2 decimals**. |
| R5 | Paytable (3 of a kind, × bet): 🍒 5 · 🍋 10 · 🔔 25 · ⭐ 50 · 7️⃣ 100. Any 2 🍒 pays 2×. `/api/paytable` must match what is actually paid. |
| R6 | The same `requestId` sent twice → the **same round** is returned and the bet is charged **once**. |
| R7 | Every `/api/*` endpoint except `/api/session`, `/api/paytable` and `/api/config` needs `Authorization: Bearer <token>`. A missing, invalid or expired token → `401`. |
| R8 | A player can only see their own rounds. Someone else's `roundId` → `404`. |
| R9 | The UI never lets the player choose an invalid bet. Any rejected spin shows a **clear message**, and the game stays playable. |

## API at a glance

| Method | Endpoint | Auth | Purpose |
|---|---|---|---|
| GET | `/health` | – | Is the service up? Returns the version |
| GET | `/api/config` | – | Settings for the game page |
| POST | `/api/session` | – | `{"playerId": "ana"}` → token + balance |
| GET | `/api/balance` | ✅ | Current balance |
| GET | `/api/paytable` | – | Published paytable and bet limits |
| POST | `/api/spin` | ✅ | `{"bet": 1.00, "requestId": "optional-uuid"}` → round result |
| GET | `/api/history?limit=10` | ✅ | Latest rounds, newest first |
| GET | `/api/history/{roundId}` | ✅ | One round |

Interactive docs: http://localhost:8000/docs

## QA tools

| Tool | What it does |
|---|---|
| `X-Debug-Outcome: BELL,BELL,BELL` header on `POST /api/spin` | Forces the reels, so a test is repeatable |
| `/?debug=1` on the game page | Shows a "force next outcome" picker |
| `window.slotLab.state` / `window.slotLab.forceNext("...")` in the Console | Reads the canvas game's state, forces the next outcome |
| `X-Request-ID` response header | Matches the `[req=...]` in `logs/game.log` |
| `SLOTLAB_SEEDED_BUGS=0` | Starts the fixed build (`.\scripts\start.ps1 -Fixed`) |
