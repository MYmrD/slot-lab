"""API tests with pytest + requests.

Run:   pytest tests/api -v
Each test follows: Arrange (set up) -> Act (call the API) -> Assert (check).

The tests are written against the requirements in docs/requirements.md, not against the code.
Tests marked @pytest.mark.seeded_bug fail on the practice build (they catch a bug 🐛)
and pass on the fixed build:   $env:SLOTLAB_SEEDED_BUGS = "0"; pytest
"""
import uuid

import pytest
import requests

FORCE = "X-Debug-Outcome"  # QA debug header: forces the reels, so tests are repeatable


# ---------------------------------------------------------------- the basics

def test_health(base_url):
    r = requests.get(f"{base_url}/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_new_session_starts_with_100(base_url):
    r = requests.post(f"{base_url}/api/session", json={"playerId": "ana"})
    assert r.status_code == 201
    body = r.json()
    assert body["balance"] == 100.00
    assert body["currency"] == "EUR"
    assert len(body["token"]) == 32


def test_balance_without_token_is_401(base_url):
    r = requests.get(f"{base_url}/api/balance")
    assert r.status_code == 401


def test_losing_spin_takes_the_bet(base_url, auth):
    r = requests.post(f"{base_url}/api/spin", json={"bet": 1.00},
                      headers={**auth, FORCE: "LEMON,BELL,STAR"})
    assert r.status_code == 200
    assert r.json()["win"] == 0
    assert r.json()["balance"] == 99.00


@pytest.mark.parametrize("bad_bet", [-1, 0.05, 10.10, 500])
def test_invalid_bets_are_rejected(base_url, auth, bad_bet):
    r = requests.post(f"{base_url}/api/spin", json={"bet": bad_bet}, headers=auth)
    assert r.status_code == 400


# ---------------------------------------------------------------- 🐛 payouts and access (these catch seeded bugs)

@pytest.mark.seeded_bug("B5")
def test_three_bells_pay_as_published(base_url, auth):
    paytable = requests.get(f"{base_url}/api/paytable").json()["threeOfAKind"]
    r = requests.post(f"{base_url}/api/spin", json={"bet": 1.00},
                      headers={**auth, FORCE: "BELL,BELL,BELL"})
    assert r.json()["win"] == 1.00 * paytable["BELL"]


@pytest.mark.parametrize("reels, paytable_key", [
    ("CHERRY,CHERRY,CHERRY", "CHERRY"),
    ("LEMON,LEMON,LEMON", "LEMON"),
    pytest.param("BELL,BELL,BELL", "BELL", marks=pytest.mark.seeded_bug("B5")),
    ("STAR,STAR,STAR", "STAR"),
    ("SEVEN,SEVEN,SEVEN", "SEVEN"),
    ("CHERRY,CHERRY,LEMON", "twoCherries"),
    ("LEMON,BELL,STAR", None),                    # no win
])
def test_every_outcome_pays_as_published(base_url, auth, reels, paytable_key):
    """Each outcome pays bet × the multiplier from /api/paytable (R5). Same check as tools/devtools/payout-checker.js."""
    paytable = requests.get(f"{base_url}/api/paytable").json()
    if paytable_key is None:
        multiplier = 0
    elif paytable_key == "twoCherries":
        multiplier = paytable["twoCherries"]
    else:
        multiplier = paytable["threeOfAKind"][paytable_key]
    bet = 1.30
    r = requests.post(f"{base_url}/api/spin", json={"bet": bet}, headers={**auth, FORCE: reels})
    assert r.status_code == 200
    assert r.json()["win"] == round(bet * multiplier, 2), f"{reels} should pay ×{multiplier}"


@pytest.mark.seeded_bug("B4")
def test_history_with_invalid_token_is_401(base_url):
    r = requests.get(f"{base_url}/api/history",
                     headers={"Authorization": "Bearer not-a-real-token"})
    assert r.status_code == 401


# ---------------------------------------------------------------- bets, money and privacy

@pytest.mark.seeded_bug("B1")
def test_zero_bet_is_rejected(base_url, auth):
    # BUG-005: the minimum bet is 0.10, so 0 must be refused
    r = requests.post(f"{base_url}/api/spin", json={"bet": 0}, headers=auth)
    assert r.status_code == 400


@pytest.mark.seeded_bug("B2")
def test_balance_has_two_decimals_after_many_small_spins(base_url, auth):
    # BUG-006: 10 losing spins of 0.10 must leave exactly 99.00
    headers = {**auth, FORCE: "LEMON,BELL,STAR"}
    for _ in range(10):
        r = requests.post(f"{base_url}/api/spin", json={"bet": 0.10}, headers=headers)
        assert r.status_code == 200

    balance = requests.get(f"{base_url}/api/balance", headers=auth).json()["balance"]
    assert balance == 99.00


@pytest.mark.seeded_bug("B3")
def test_same_request_id_is_charged_once(base_url, auth):
    # BUG-007: the same requestId twice must be one round and one charge
    request_id = str(uuid.uuid4())
    body = {"bet": 1.00, "requestId": request_id}
    headers = {**auth, FORCE: "LEMON,BELL,STAR"}

    first = requests.post(f"{base_url}/api/spin", json=body, headers=headers)
    second = requests.post(f"{base_url}/api/spin", json=body, headers=headers)

    assert first.status_code == 200
    assert second.status_code == 200
    assert second.json()["balance"] == 99.00
    assert second.json()["roundId"] == first.json()["roundId"]


def test_bet_bigger_than_balance_is_rejected(base_url, auth):
    # Lose all 100.00 first: 10 losing spins of 10.00
    headers = {**auth, FORCE: "LEMON,BELL,STAR"}
    for _ in range(10):
        r = requests.post(f"{base_url}/api/spin", json={"bet": 10.00}, headers=headers)
        assert r.status_code == 200
    assert r.json()["balance"] == 0

    r = requests.post(f"{base_url}/api/spin", json={"bet": 1.00}, headers=headers)
    assert r.status_code == 400
    assert r.json()["detail"] == "Insufficient funds"


def test_round_details_of_another_player_is_404(base_url, auth):
    # Player A (auth) makes a spin
    spin = requests.post(f"{base_url}/api/spin", json={"bet": 1.00}, headers=auth)
    round_url = f"{base_url}/api/history/{spin.json()['roundId']}"

    # Player B joins and gets their own token
    session = requests.post(f"{base_url}/api/session", json={"playerId": "player-b"})
    player_b = {"Authorization": f"Bearer {session.json()['token']}"}

    assert requests.get(round_url, headers=auth).status_code == 200
    assert requests.get(round_url, headers=player_b).status_code == 404
