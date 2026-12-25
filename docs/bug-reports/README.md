# 🐞 Bug reports

The main place for bugs is **GitHub Issues** (the repo's Issues tab → *New issue* → *Bug report*).
It works like Jira: one issue per bug, with labels, comments and a board.

This folder keeps the written reports, with their log evidence, inside the repo.

## ⚡ The fast way
Reproduce the bug, copy the `X-Request-ID` from DevTools, then in the slot-lab folder:
```powershell
python scripts/report_bug.py --req <request-id>
```
It asks for the title, steps, expected and actual result, copies the matching lines from `logs/game.log`,
writes `BUG-###-….md` here and adds it to the list below. Add `--attach <file>` for screenshots or HAR files.

## Bug list
<!-- BUG-LIST:START -->
| ID | Title | Area | Severity | Req | Status |
|---|---|---|---|---|---|
| [BUG-001](BUG-001-player-is-able-to-place-bets-higher-than.md) | Player is able to place bets higher than the designed maximum value | UI | Major | R2 | 🆕 New |
| [BUG-002](BUG-002-player-is-able-to-place-bets-higher-than.md) | Player is able to place bets higher than the available balance | UI | Major | R9 | 🆕 New |
| [BUG-003](BUG-003-3x-bell-pays-20x-bet-instead-of-the-desi.md) | 3x BELL pays 20x bet instead of the designed 25x | API | Critical | R5 | 🆕 New |
| [BUG-004](BUG-004-the-game-does-not-verify-the-saved-value.md) | The game does not verify the saved value from Application > Local Storage > slotlab.bet | UI | Major | R9 | 🆕 New |
| [BUG-005](BUG-005-bet-0-returns-response-code-200-instead-.md) | Bet = 0 returns response code 200, instead of status code 400 | API | Major | R2 | 🆕 New |
| [BUG-006](BUG-006-the-balance-after-spinning-is-not-rounde.md) | The balance after Spinning is not rounded to having only 2 decimals | API | Major | R4 | 🆕 New |
| [BUG-007](BUG-007-server-does-not-detect-a-request-that-is.md) | Server does not detect a request that is duplicated, the player being charged twice | API | Critical | R6 | 🆕 New |
| [BUG-008](BUG-008-attempting-to-access-the-spin-history-wi.md) | Attempting to access the spin History without an API token or with an Invalid token results in Error 500 | API | Major | R7 | 🆕 New |
<!-- BUG-LIST:END -->

Update the **Status** by hand as the bug moves on: 🆕 New → 🔧 Fixed → ✅ Verified (or 🔁 Reopened).

For longer write-ups, such as an **incident summary** for the practice log, name files like `incident-wallet-timeouts.md`.

## Template
```
Title:          [Area] Short description of what's wrong
Environment:    local / Docker · Slot Lab v1.4.2 · practice build · Chrome · Windows 10
Requirement:    R4
Preconditions:  new session, balance 100.00
Steps:          1. ...  2. ...  3. ...
Expected:       ...
Actual:         ...
Evidence:       response body, screenshot, console error, log lines with req=<id>
Severity:       Critical / Major / Minor / Trivial
```

## Incident summary template
```
Summary:      one sentence
Impact:       who was affected, how many, how much money
Timeline:     first sign → peak → recovery (times from the log)
Root cause:   what failed and why
Evidence:     log lines, request IDs
Follow-ups:   what should change (alerting, retries, refunds…)
```
