"""In-memory storage for sessions and rounds. Everything resets when the server restarts."""
import secrets
import time
from dataclasses import dataclass, field

from app.config import CURRENCY, SESSION_TTL_SECONDS, START_BALANCE


@dataclass
class Session:
    token: str
    player_id: str
    balance: float = START_BALANCE
    currency: str = CURRENCY
    created: float = field(default_factory=time.time)
    round_ids: list[str] = field(default_factory=list)
    rounds_by_request: dict[str, str] = field(default_factory=dict)  # requestId -> roundId

    @property
    def expired(self) -> bool:
        return time.time() - self.created > SESSION_TTL_SECONDS


SESSIONS: dict[str, Session] = {}
ROUNDS: dict[str, dict] = {}
_round_counter = 0


def create_session(player_id: str) -> Session:
    session = Session(token=secrets.token_hex(16), player_id=player_id)
    SESSIONS[session.token] = session
    return session


def next_round_id() -> str:
    global _round_counter
    _round_counter += 1
    return f"r-{_round_counter:06d}"


def save_round(session: Session, round_data: dict, request_id: str | None) -> None:
    ROUNDS[round_data["roundId"]] = round_data
    session.round_ids.append(round_data["roundId"])
    if request_id:
        session.rounds_by_request[request_id] = round_data["roundId"]
