# 🗺️ Exercises

Tick them off as you go: the checkboxes work on GitHub when you edit this file. 🙂
Start the game first (see the README) and keep [requirements.md](requirements.md) open.

---

## 📮 1. Postman
- [ ] **Import** both files from `postman/`, select the *Slot Lab - local* environment
- [ ] Run folder **1 Happy path** request by request, and watch `token` / `balance` appear in the environment
- [ ] **Run collection**: each failed test is a bug → write a bug report (GitHub Issue)
- [ ] Add your own requests, each with a `pm.test`. Ideas: bet bigger than balance, another player's `roundId` → 404, a missing `bet` field
- [ ] Run it in the terminal like CI does:
  ```powershell
  newman run postman\slot-lab.postman_collection.json -e postman\local.postman_environment.json -r cli,htmlextra
  ```
- [ ] Export your improved collection back into `postman/` and commit it

## 🛠️ 2. Chrome DevTools (open http://localhost:8000/?debug=1, press F12)
- [ ] **Network:** spin → Headers / Payload / Response. Find `X-Request-ID`, then find it in `logs\game.log` 🔗
- [ ] **Network:** spin with bet 0.10 a few times. Is the raw balance what the UI shows?
- [ ] **Console:** raise the bet as high as the UI allows and spin. What appears? What does the player see?
- [ ] **Application → Local Storage:** delete `slotlab.token` and reload. Set `slotlab.bet` to `abc` and reload.
- [ ] **Network → Offline** mid-spin, then back online. Does the game recover?
- [ ] **Device mode** (Ctrl+Shift+M): iPhone SE, Pixel, iPad, portrait and landscape
- [ ] **Copy as cURL** on a spin → Postman → Import → Raw text
- [ ] **Console:** `slotLab.state`, then `slotLab.forceNext("SEVEN,SEVEN,SEVEN")` and spin 🎉
- [ ] **Snippets:** add `tools/devtools/payout-checker.js` (Sources → Snippets), run it, play. Then `await payoutChecker.runAll()`
- [ ] Extend the snippet: also check the balance after each spin (R4)

## 🐧 3. Unix and logs
Git Bash for Linux commands, or PowerShell for the Windows versions.
- [ ] Watch the log live while you play: `tail -f logs/game.log` · `Get-Content logs\game.log -Wait -Tail 20`
- [ ] Only errors: `grep -n ERROR logs/game.log` · `Select-String ERROR logs\game.log`
- [ ] **Incident** in `practice-logs/incident-1980-01-01.log`:
  > 🎫 *"Player p1027 says a big win around 21:07 was never paid."*
  - [ ] How many ERROR lines are there?
  - [ ] What happened to p1027 around 21:07? Which round, how much?
  - [ ] When did the wallet problems start and end?
  - [ ] Which other players were affected, and for how much?
  - [ ] Root cause? Write an incident summary in `docs/bug-reports/`

## 🐍 4. Python scripting
- [ ] Read `scripts/log_report.py`, then run it:
  `python scripts/log_report.py practice-logs/incident-1980-01-01.log`
- [ ] Its output should match your answers from exercise 3

## 🤖 5. pytest + Playwright
```powershell
pytest tests/api -v                                   # API tests
pytest tests/ui -v --headed --slowmo 400              # watch the browser
pytest -m seeded_bug -v                               # only the bug-catching tests
pytest tests/ui --device "iPhone 13" -v               # mobile emulation
playwright codegen http://localhost:8000/?debug=1     # record clicks as code
playwright show-trace test-results\<folder>\trace.zip # after a failed UI test
```
- [ ] Pick a requirement that has no test yet and write one
- [ ] Tag tests that catch a seeded bug: `@pytest.mark.seeded_bug("B1")`
- [ ] **Prove your tests:** they should fail on the practice build and pass on the fixed one:
  ```powershell
  $env:SLOTLAB_SEEDED_BUGS = "0"; pytest -v      # fixed build: all green
  $env:SLOTLAB_SEEDED_BUGS = "1"; pytest -v      # practice build: your bug tests go red
  ```
  (If a server is already running, pytest uses it. Stop it first, or start it with `.\scripts\start.ps1 -Fixed`.)

## 🐳 6. Docker (needs virtualization ON in the BIOS)
Stop the Python server first: both use port 8000.
- [ ] `docker compose up -d --build` → `docker compose ps` → open the game
- [ ] `docker compose logs -f game` while you play
- [ ] `docker compose exec game sh` → `ls`, `cat app/config.py`, `exit`
- [ ] Run pytest and Newman against the container: same results
- [ ] **Break it:** set `MAX_BET: "abc"` → `docker compose up -d` → find out why using only `ps` and `logs`. Fix, retest
- [ ] Switch to the fixed build: `SLOTLAB_SEEDED_BUGS: "0"` → `docker compose up -d` → retest
- [ ] `docker compose down`

## 🔄 7. Git, GitHub and CI
- [ ] Push the project to GitHub: the **Actions** tab runs `.github/workflows/tests.yml`
- [ ] Read the result: *fixed build* 🟢, *practice build* 🔴 (expected). Which steps failed? Download the artifacts
- [ ] File every bug you found as a **GitHub Issue** (the bug template opens automatically)
- [ ] Make a **Project board** (Projects → New → Board): To do / In progress / Done, with your issues on it
- [ ] **Fix one bug in a branch:** `git switch -c fix/b5-bell-payout` → fix it in `app/` → push → open a **Pull Request** → CI runs → merge
  (Fixing means removing the seeded branch for that bug. Then the practice build has one fewer failure.)
