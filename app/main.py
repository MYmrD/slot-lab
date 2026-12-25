"""Slot Lab API: a small fake slot-game backend for QA practice.

Run:   python -m uvicorn app.main:app --reload --port 8000
Docs:  http://localhost:8000/docs
"""
import logging
import time
import uuid

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app import config, game, store
from app.config import SEEDED_BUGS

# ---------------------------------------------------------------- logging
config.LOG_DIR.mkdir(exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[
        logging.FileHandler(config.LOG_DIR / "game.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
log = logging.getLogger("slotlab")

app = FastAPI(
    title="Slot Lab API",
    version=config.APP_VERSION,
    description="Fake slot-game backend for QA practice. All amounts are in EUR.",
)
log.info("Slot Lab %s starting (seeded bugs: %s)", config.APP_VERSION, "ON" if SEEDED_BUGS else "OFF")


# ---------------------------------------------------------------- middleware
@app.middleware("http")
async def add_request_id(request: Request, call_next):
    """Give every request an ID, log it, and return it as the X-Request-ID header."""
    req_id = uuid.uuid4().hex[:8]
    request.state.req_id = req_id
    start = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        log.exception("[req=%s] unhandled error on %s %s", req_id, request.method, request.url.path)
        response = JSONResponse({"detail": "Internal Server Error"}, status_code=500)
    elapsed_ms = (time.perf_counter() - start) * 1000
    if request.url.path.startswith("/api") or request.url.path == "/health":
        log.info("[req=%s] %s %s -> %s (%.0f ms)", req_id, request.method,
                 request.url.path, response.status_code, elapsed_ms)
    response.headers["X-Request-ID"] = req_id
    return response


# ---------------------------------------------------------------- helpers
def require_session(authorization: str | None) -> store.Session:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Missing or malformed Authorization header")
    session = store.SESSIONS.get(authorization.removeprefix("Bearer "))
    if session is None:
        raise HTTPException(401, "Invalid session token")
    if session.expired:
        raise HTTPException(401, "Session expired")
    return session


def validate_bet(bet: float, balance: float) -> None:
    too_small = (bet < 0 or 0 < bet < config.MIN_BET) if SEEDED_BUGS else bet < config.MIN_BET  # B1
    if too_small:
        raise HTTPException(400, f"Bet must be at least {config.MIN_BET:.2f}")
    if bet > config.MAX_BET:
        raise HTTPException(400, f"Bet must not exceed {config.MAX_BET:.2f}")
    if bet > balance:
        raise HTTPException(400, "Insufficient funds")


# ---------------------------------------------------------------- request bodies
class SessionIn(BaseModel):
    playerId: str = Field(min_length=1, max_length=64, examples=["qa-tester"])
    currency: str = Field(default=config.CURRENCY, examples=["EUR"])


class SpinIn(BaseModel):
    bet: float = Field(examples=[1.00])
    requestId: str | None = Field(default=None, description="Send the same value again to retry safely.")


# ---------------------------------------------------------------- routes
@app.get("/health", tags=["system"])
def health():
    return {"status": "ok", "version": config.APP_VERSION}


@app.get("/api/config", tags=["system"], summary="Settings the game page needs")
def client_config():
    img = config.STATIC_DIR / "img"
    return {
        "version": config.APP_VERSION,
        "minBet": config.MIN_BET,
        "maxBet": config.MAX_BET,
        "betStep": config.BET_STEP,
        "seededBugs": SEEDED_BUGS,
        "assets": {
            "symbols": all((img / "symbols" / f"{s.lower()}.png").exists() for s in game.SYMBOLS),
            "logo": (img / "logo.png").exists(),
            "background": (img / "background.jpg").exists(),
            "favicon": (img / "favicon.png").exists(),
        },
    }


@app.post("/api/session", status_code=201, tags=["player"])
def create_session(body: SessionIn, request: Request):
    if body.currency != config.CURRENCY:
        raise HTTPException(400, f"Only {config.CURRENCY} is supported")
    session = store.create_session(body.playerId)
    log.info("[req=%s] session created player=%s", request.state.req_id, session.player_id)
    return {"token": session.token, "playerId": session.player_id,
            "balance": session.balance, "currency": session.currency}


@app.get("/api/balance", tags=["player"])
def balance(authorization: str | None = Header(default=None)):
    session = require_session(authorization)
    return {"playerId": session.player_id, "balance": session.balance, "currency": session.currency}


@app.get("/api/paytable", tags=["game"])
def paytable():
    return {"threeOfAKind": game.PAYTABLE, "twoCherries": game.TWO_CHERRIES,
            "minBet": config.MIN_BET, "maxBet": config.MAX_BET, "betStep": config.BET_STEP}


@app.post("/api/spin", tags=["game"])
def spin(body: SpinIn, request: Request,
         authorization: str | None = Header(default=None),
         x_debug_outcome: str | None = Header(default=None, description="QA only, e.g. BELL,BELL,BELL")):
    session = require_session(authorization)
    req_id = request.state.req_id

    # Retry with the same requestId: return the original round, don't charge again.
    if body.requestId and body.requestId in session.rounds_by_request and not SEEDED_BUGS:  # B3
        log.info("[req=%s] duplicate requestId=%s player=%s", req_id, body.requestId, session.player_id)
        return store.ROUNDS[session.rounds_by_request[body.requestId]]

    try:
        validate_bet(body.bet, session.balance)
    except HTTPException as error:
        log.warning("[req=%s] spin rejected player=%s bet=%s reason=%s",
                    req_id, session.player_id, body.bet, error.detail)
        raise

    if x_debug_outcome and config.DEBUG_TOOLS:
        reels = game.parse_forced_reels(x_debug_outcome)
        if reels is None:
            raise HTTPException(400, f"X-Debug-Outcome must be 3 of {game.SYMBOLS}")
    else:
        reels = game.random_reels()

    win = game.win_for(reels, body.bet)
    new_balance = session.balance - body.bet + win
    session.balance = new_balance if SEEDED_BUGS else round(new_balance, 2)  # B2

    round_data = {
        "roundId": store.next_round_id(),
        "playerId": session.player_id,
        "bet": body.bet,
        "reels": reels,
        "win": win,
        "balance": session.balance,
        "time": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    store.save_round(session, round_data, body.requestId)
    log.info("[req=%s] spin player=%s round=%s bet=%s reels=%s win=%s balance=%s",
             req_id, session.player_id, round_data["roundId"], body.bet, ",".join(reels),
             win, session.balance)
    return round_data


@app.get("/api/history", tags=["game"])
def history(authorization: str | None = Header(default=None), limit: int = 10):
    if SEEDED_BUGS:  # B4
        session = store.SESSIONS[(authorization or "").removeprefix("Bearer ")]
    else:
        session = require_session(authorization)
    latest_first = session.round_ids[-limit:][::-1] if limit > 0 else []
    return {"playerId": session.player_id, "rounds": [store.ROUNDS[i] for i in latest_first]}


@app.get("/api/history/{round_id}", tags=["game"])
def round_details(round_id: str, authorization: str | None = Header(default=None)):
    session = require_session(authorization)
    if round_id not in session.round_ids:  # unknown, or someone else's round
        raise HTTPException(404, "Round not found")
    return store.ROUNDS[round_id]


# ---------------------------------------------------------------- game page
app.mount("/static", StaticFiles(directory=config.STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(config.STATIC_DIR / "index.html")
