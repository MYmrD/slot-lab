"""Summarise a Slot Lab log file: unpaid wins, slow requests and why they were slow.

Run:  python scripts/log_report.py practice-logs/incident-1980-01-01.log

Ends with exit code 1 if any win was not paid, so CI/CD can use it as a check.
"""
import re
import sys
from collections import Counter
from pathlib import Path

LINE = re.compile(r"^(?P<date>\S+) (?P<time>\S+) (?P<level>[A-Z]+) (?P<message>.*)$")


def read_entries(path: Path) -> list[dict]:
    """Parse log lines into dicts. Traceback lines (no timestamp) are skipped."""
    entries = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        match = LINE.match(raw)
        if match:
            entries.append(match.groupdict())
    return entries


def count_by_level(entries: list[dict]) -> Counter:
    """How many INFO / WARNING / ERROR lines?"""
    return Counter(entry["level"] for entry in entries)


def failed_wallet_credits(entries: list[dict]) -> list[dict]:
    """Every win the wallet failed to pay, with its time, request, player, round and amount."""
    credits = []
    for entry in entries:
        if "wallet credit failed" in entry["message"]:
            found = re.search(r"req=(\w+).*player=(\S+) round=(\S+) amount=(\S+)", entry["message"])
            credits.append({
                "time": entry["time"],
                "request": found.group(1),
                "player": found.group(2),
                "round": found.group(3),
                "amount": found.group(4),
            })
    return credits


def slowest_requests(entries: list[dict], top: int = 5) -> list[tuple[int, str]]:
    """The `top` slowest requests, as (milliseconds, line)."""
    requests = []
    for entry in entries:
        found = re.search(r"\((\d+) ms\)$", entry["message"])
        if found:
            requests.append((int(found.group(1)), entry["message"]))
    requests.sort(reverse=True)
    return requests[:top]

def slow_request_times(entries: list[dict], limit: int = 1000) -> dict[str, int]:
    """Every request that took `limit` ms or longer, as {request: milliseconds}."""
    slow = {}
    for ms, line in slowest_requests(entries, top=len(entries)):
        if ms >= limit:
            found = re.search(r"req=(\w+)", line)
            slow[found.group(1)] = ms
    return slow

def slow_reasons(entries: list[dict], slow: dict[str, int]) -> dict[str, str]:
    """Why was each slow request slow? Returns {request: reason}."""
    reasons = {request: "unknown" for request in slow}
    for entry in entries:
        found = re.search(r"req=(\w+)", entry["message"])
        if not found or found.group(1) not in slow:
            continue
        request = found.group(1)
        if "wallet credit failed" in entry["message"]:
            reasons[request] = "wallet timeout"
        elif "wallet latency high" in entry["message"]:
            reasons[request] = "wallet slow"
    return reasons

def win_amounts(entries: list[dict]) -> dict[str, float]:
    """How much each spin won, as {request: win}. A losing spin is 0.0."""
    wins = {}
    for entry in entries:
        found = re.search(r"req=(\w+).* win=([\d.]+)", entry["message"])
        if found:
            wins[found.group(1)] = float(found.group(2))
    return wins


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "logs/game.log")
    entries = read_entries(path)
    print(f"📄 {path}  ({len(entries)} entries)\n")

    print("By level:")
    for level, count in count_by_level(entries).most_common():
        print(f"  {level:<8} {count}")

    print("\nUnpaid wins:")
    for credit in failed_wallet_credits(entries) or ["none"]:
        print("  ", credit)

    print("\nSlowest requests:")
    for ms, line in slowest_requests(entries):
        print(f"  {ms:>6} ms  {line}")

    unpaid = failed_wallet_credits(entries)
    slow = slow_request_times(entries)
    both = [credit for credit in unpaid if credit["request"] in slow]

    print("\nSlow and unpaid:")
    for credit in both:
        print(f"  🐌 {credit['request']}  {slow[credit['request']]} ms  {credit['player']}  {credit['amount']}")
    if unpaid and slow:
        print(f"  {len(both)} of {len(unpaid)} unpaid wins were slow ({len(both) / len(unpaid):.0%})")

    wins = win_amounts(entries)
    slow_wins = [request for request in slow if wins.get(request, 0) > 0]
    slow_losses = [request for request in slow if wins.get(request) == 0]
    if slow_wins:
        print(f"\n  Slow winning spins: {len(slow_wins)}, unpaid: {len(both)} ({len(both) / len(slow_wins):.0%})")
    print(f"  Slow losing spins:  {len(slow_losses)} (nothing to pay)")

    reasons = slow_reasons(entries, slow)
    print("\nWhy were they slow?")
    for reason, count in Counter(reasons.values()).most_common():
        print(f"  {reason:<15} {count} of {len(slow)}")

    if unpaid:
        print(f"\n❌ CHECK FAILED: {len(unpaid)} unpaid wins")
        sys.exit(1)
    print("\n✅ CHECK PASSED: no unpaid wins")

if __name__ == "__main__":
    main()
