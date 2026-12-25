"""Game rules: symbols, paytable and how a spin is paid. No web code here."""
import random

from app.config import SEEDED_BUGS

SYMBOLS = ["CHERRY", "LEMON", "BELL", "STAR", "SEVEN"]
WEIGHTS = [35, 30, 18, 12, 5]  # higher = more frequent

# Published paytable: 3 of a kind pays this multiple of the bet.
PAYTABLE = {
    "CHERRY": 5,
    "LEMON": 10,
    "BELL": 25,
    "STAR": 50,
    "SEVEN": 100,
}
TWO_CHERRIES = 2  # any 2 cherries pay 2x the bet


def random_reels() -> list[str]:
    return random.choices(SYMBOLS, weights=WEIGHTS, k=3)


def parse_forced_reels(header_value: str) -> list[str] | None:
    """'BELL, bell,Bell' -> ['BELL', 'BELL', 'BELL']. None if it isn't 3 valid symbols."""
    reels = [part.strip().upper() for part in header_value.split(",")]
    if len(reels) != 3 or any(symbol not in SYMBOLS for symbol in reels):
        return None
    return reels


def multiplier_for(reels: list[str]) -> int:
    if reels[0] == reels[1] == reels[2]:
        if SEEDED_BUGS and reels[0] == "BELL":  # seeded bug B5
            return 20
        return PAYTABLE[reels[0]]
    if reels.count("CHERRY") == 2:
        return TWO_CHERRIES
    return 0


def win_for(reels: list[str], bet: float) -> float:
    return round(bet * multiplier_for(reels), 2)
