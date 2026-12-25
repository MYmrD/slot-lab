![Slot Lab banner](docs/images/banner.png)

# 🎰 Slot Lab

**A fake slot game with seeded bugs, built to practise QA end to end: API testing, browser DevTools, log investigation, test automation, Docker.**


[![tests](https://github.com/MYmrD/slot-lab/actions/workflows/tests.yml/badge.svg)](https://github.com/MYmrD/slot-lab/actions/workflows/tests.yml)

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Playwright](https://img.shields.io/badge/Playwright-2EAD33?logo=playwright&logoColor=white)
![Postman](https://img.shields.io/badge/Postman-FF6C37?logo=postman&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-2088FF?logo=githubactions&logoColor=white)

<p align="center">
  <img src="docs/images/game.png" alt="Slot Lab game page after a forced 7-7-7 win" width="420">
  &nbsp;
  <img src="docs/images/game-mobile.png" alt="Slot Lab on a phone-sized screen" width="190">
</p>

## 💡 What is this?

Slot Lab is a small slot game (a REST API plus a canvas-based web page) that **ships with 7 seeded defects** and a fake production log with an incident hidden in it.
It's a training ground: find the bugs, prove them with evidence, write them up, and automate checks that catch them.

A switch turns the bugs off (`SLOTLAB_SEEDED_BUGS=0`), so the same test suite can prove two things:

| Build | Expected result | What it proves |
|---|---|---|
| 🟢 **Fixed** (`0`) | every test passes | the tests are correct |
| 🔴 **Practice** (`1`) | the bug-catching tests fail | the tests actually catch bugs |

CI runs both on every push.

## 🧰 What it demonstrates

| Skill | Where to look |
|---|---|
| **API testing** with Postman: environments, chaining, `pm.test`, negative and idempotency cases | [`postman/`](postman/) |
| **Newman**: the same Postman tests from the command line | [`postman/`](postman/) |
| **API automation** with pytest + requests | [`tests/api/`](tests/api/) |
| **UI automation** with Playwright (Python), Page Object Model, network assertions, a canvas test hook | [`tests/ui/`](tests/ui/) |
| **Bug reporting**: steps, expected and actual results, severity, screenshots and server log lines | [`docs/bug-reports/`](docs/bug-reports/) |
| **Chrome DevTools**: Network, Console and Local Storage used as bug evidence | [BUG-004](docs/bug-reports/BUG-004-the-game-does-not-verify-the-saved-value.md), [BUG-006](docs/bug-reports/BUG-006-the-balance-after-spinning-is-not-rounde.md) |
| **Python log analysis**: finds unpaid wins, links them to slow requests, and exits with an error so CI can fail | [`scripts/log_report.py`](scripts/log_report.py) |
| **Docker** and docker compose, config via environment variables, health checks | [`Dockerfile`](Dockerfile), [`docker-compose.yml`](docker-compose.yml) |
| **CI/CD** with GitHub Actions: build matrix, artifacts, quality gate | [`.github/workflows/`](.github/workflows/) |

## 🏗️ How it fits together

```mermaid
flowchart LR
    subgraph Browser
        UI["Game page<br/>(canvas + buttons)"]
    end
    subgraph Server["Slot Lab server (FastAPI)"]
        API["/api/* endpoints"] --> Game["game.py<br/>paytable + reels"]
        API --> Store["store.py<br/>sessions + rounds"]
        API --> Log[("logs/game.log")]
    end
    UI -- fetch --> API
    Postman["Postman / Newman"] --> API
    Pytest["pytest + Playwright"] --> UI
    Pytest --> API
    CI["GitHub Actions"] --> Postman
    CI --> Pytest
```


## 🤖 Built with Claude Code

I built this while preparing for a QA role, using **Claude Code** as an AI programmer teammate.
Claude Code generated the application, the seeded bugs and the starter tests from my requests. I used it to learn how each tool works, then did the testing myself. 

The following were automated based on my requests:

| Automation | What it does |
|---|---|
| 🐞 [Bug report script](scripts/report_bug.py) | Creates a bug report and adds the matching server log lines and screenshots |
| 🔎 [Payout checker](tools/devtools/payout-checker.js) | A Chrome DevTools snippet that compares every spin with the paytable and flags wrong payouts in the Console |
| 📄 [Log report](scripts/log_report.py) | Finds unpaid wins, shows how many came from slow requests and why, then passes or fails |
| 🔌 [API regression tests](tests/api/test_api.py) | Bet of 0, a repeated `requestId`, balance decimals, not enough balance, another player's round |
| 🎭 [UI regression tests](tests/ui/test_ui.py) | In a real browser: the bet can't go above the maximum, and 6 broken saved bets ([BUG-004](docs/bug-reports/BUG-004-the-game-does-not-verify-the-saved-value.md)) go back to 1.00 |
| 🚀 [GitHub Actions](.github/workflows/tests.yml) | On every push, runs pytest, Playwright, Newman and the log check on both builds. The fixed build must pass. The practice build is expected to fail because of its seeded bugs, so it uses `continue-on-error` to not fail the whole run |



## 🚀 Quick start (Windows)

```powershell
git clone https://github.com/MYmrD/slot-lab.git
cd slot-lab
Set-ExecutionPolicy -Scope Process Bypass   # lets the scripts run in this window only
.\scripts\setup.ps1                         # one time: Python packages + Chromium
.\scripts\start.ps1                         # practice build  (or: .\scripts\start.ps1 -Fixed)
```

- 🎮 Game: http://localhost:8000 · with QA tools: http://localhost:8000/?debug=1
- 📖 API docs: http://localhost:8000/docs

**Or with Docker:** `docker compose up -d --build`

## 🧪 Running the tests

In a second terminal, in the `slot-lab` folder:
```powershell
Set-ExecutionPolicy -Scope Process Bypass       # once per window: lets this window run .ps1 scripts
& "$HOME\.venvs\slot-lab\Scripts\Activate.ps1"  # once per window: (slot-lab) appears in front
pytest -v                                    # API + UI
pytest -m seeded_bug -v                      # only the bug-catching tests
newman run postman\slot-lab.postman_collection.json -e postman\local.postman_environment.json
```
pytest starts the server by itself if one isn't running.


## ⚙️ How to run the automations

Start the game first ([Quick start](#-quick-start-windows)), then use a second terminal in the `slot-lab` folder with the environment activated ([Running the tests](#-running-the-tests)).

| Automation | How to start it | What you should see |
|---|---|---|
| 🔌 **API tests** | `pytest tests/api -v` | Practice build: only the seeded bugs fail. Fixed build: all pass |
| 🎭 **UI tests** | `pytest tests/ui -v` (add `--headed --slowmo 400` to watch) | The same, in a real browser |
| 📮 **Postman tests** | Once: `npm install -g newman` (needs [Node.js](https://nodejs.org)). Then the `newman run` command above | A pass or fail for each check |
| 📄 **Log report** | `python scripts/log_report.py practice-logs/incident-1980-01-01.log` | 7 unpaid wins, why they happened, and `CHECK FAILED` |
| 🐞 **Bug report** | `python scripts/report_bug.py --req <request-id> --attach <path-to-screenshot>` | It asks for the details, then writes the report to `docs/bug-reports/`, with the matching log lines and your screenshot | 
| 🔎 **Payout checker** | See below | Correct payouts in green, wrong ones in red |

- **Your own game log:** `python scripts/log_report.py logs/game.log`
- **Where's the request ID?** Chrome DevTools → Network → click a request → Headers → `X-Request-ID`
- **Screenshots** are optional. Use the full path, in quotes: `--attach "C:\Users\<you>\Downloads\bug.png"`. For more than one, repeat `--attach`
- **Bug report example:** `python scripts/report_bug.py --req fe864928 --attach "C:\Users\<you>\Downloads\bug.png"`

**Payout checker in Chrome:**
1. Open http://localhost:8000/?debug=1 and press F12 → **Sources** → **Snippets** (it may be behind **»**).
2. **+ New snippet** → paste [`payout-checker.js`](tools/devtools/payout-checker.js) → Ctrl+S.
3. Right-click the snippet → **Run** (again after each page reload).
4. Play, or type `await payoutChecker.runAll()` in the Console to check every outcome.


## 📚 Docs

| | |
|---|---|
| 📜 [Requirements](docs/requirements.md) | the spec to test against, API overview, QA tools |
| 🗺️ [Exercises](docs/exercises.md) | step-by-step practice for every tool, with checkboxes |
| 🐞 [Bug reports](docs/bug-reports/) | bug list and reports with log evidence, written by `scripts/report_bug.py` |
| 🙈 [Seeded bugs](docs/seeded-bugs.md) | the answers, spoilers! |


## 📁 Project structure

```
app/                 game server (FastAPI) and game page (static/)
tests/api/           API tests (pytest + requests)
tests/ui/            UI tests (Playwright) + page object
postman/             Postman collection and environment
practice-logs/       a "production" log with an incident to investigate
scripts/             setup, start, screenshots, log report, bug reports
tools/devtools/      payout checker for the Chrome Console
docs/                requirements, exercises, bug reports
.github/             CI workflow, bug report form, PR template
```

## 📝 License and credits

MIT, see [LICENSE](LICENSE). A practice project: no real money and no real gambling.
Art generated with ChatGPT.
