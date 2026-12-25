"""Gathers the evidence for a bug and writes the bug report for you.

Run it from the slot-lab folder, after you've reproduced the bug:

    python scripts/report_bug.py --req fe864928
    python scripts/report_bug.py --req fe864928 --req 1a2b3c4d --attach D:\\slot-lab\\b6.png

--req      the X-Request-ID from DevTools -> Network -> (request) -> Headers -> Response Headers.
           Repeat it for several requests. Without it, the latest warnings and errors are used.
--attach   a screenshot, HAR file or saved Console log to copy next to the report. Repeatable.

It asks for the title, steps, expected and actual result, then:
  1. copies the matching lines (and any traceback) out of logs/game.log
  2. asks the running server for its version and build (practice or fixed)
  3. writes docs/bug-reports/BUG-###-<title>.md
  4. adds a row to the bug list in docs/bug-reports/README.md
"""
import argparse
import platform
import re
import shutil
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "docs" / "bug-reports"
INDEX = REPORTS / "README.md"
START, END = "<!-- BUG-LIST:START -->", "<!-- BUG-LIST:END -->"
TIMESTAMP = re.compile(r"^\d{4}-\d{2}-\d{2} [\d:,]+ ")

AREAS = ["API", "UI", "Logs", "Docker", "CI", "Other"]
SEVERITIES = ["Critical", "Major", "Minor", "Trivial"]


# ---------------------------------------------------------------- evidence
def log_lines_for(log_file: Path, request_ids: list[str], fallback: int = 20) -> list[str]:
    """Lines tagged with one of the request IDs, plus the traceback lines that follow them.
    With no IDs: the latest `fallback` WARNING/ERROR entries."""
    if not log_file.exists():
        return [f"(no log file at {log_file})"]
    lines = log_file.read_text(encoding="utf-8", errors="replace").splitlines()

    if request_ids:
        tags = [f"[req={rid}]" for rid in request_ids]
        keep = lambda line: any(tag in line for tag in tags)
    else:
        keep = lambda line: " WARNING " in line or " ERROR " in line

    entries, inside = [], False           # one entry = a log line + its traceback lines
    for line in lines:
        if TIMESTAMP.match(line):
            inside = keep(line)
            if inside:
                entries.append([TIMESTAMP.sub("", line)])  # no dates in the report
        elif inside:
            entries[-1].append(line)
    if not request_ids:
        entries = entries[-fallback:]
    return [line for entry in entries for line in entry]


def server_info(base_url: str) -> str:
    try:
        cfg = requests.get(f"{base_url}/api/config", timeout=2).json()
        build = "practice build (seeded bugs ON)" if cfg.get("seededBugs") else "fixed build"
        return f"Slot Lab v{cfg.get('version', '?')} · {build} · {base_url}"
    except requests.RequestException:
        return f"Slot Lab (server not reachable at {base_url}, version unknown)"


# ---------------------------------------------------------------- questions
def ask(label: str, current: str | None = None, multiline: bool = False) -> str:
    if current:
        return current
    if not multiline:
        return input(f"{label}: ").strip()
    print(f"{label} (one per line, empty line to finish):")
    rows = iter(lambda: input("  > ").strip(), "")
    return "\n".join(rows)


def choose(label: str, options: list[str], current: str | None = None) -> str:
    if current:
        return current
    answer = input(f"{label} {'/'.join(options)}: ").strip().lower()
    return next((o for o in options if o.lower().startswith(answer)), options[-1]) if answer else options[-1]


def numbered(text: str) -> str:
    steps = [s.strip() for s in re.split(r"\n|\s*\|\s*", text) if s.strip()]
    return "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1))


# ---------------------------------------------------------------- writing
def next_bug_id() -> str:
    numbers = [int(m.group(1)) for p in REPORTS.glob("BUG-*.md") if (m := re.match(r"BUG-(\d+)", p.name))]
    return f"BUG-{max(numbers, default=0) + 1:03d}"


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:40] or "bug"


def add_to_index(bug_id: str, filename: str, title: str, area: str, severity: str, req: str) -> None:
    text = INDEX.read_text(encoding="utf-8")
    if START not in text:
        text += (f"\n## Bug list\n{START}\n| ID | Title | Area | Severity | Req | Status |\n"
                 f"|---|---|---|---|---|---|\n{END}\n")
    row = f"| [{bug_id}]({filename}) | {title} | {area} | {severity} | {req} | 🆕 New |\n"
    INDEX.write_text(text.replace(END, row + END), encoding="utf-8")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Gather evidence and write a bug report.")
    parser.add_argument("--req", action="append", default=[], help="X-Request-ID (repeatable)")
    parser.add_argument("--attach", action="append", default=[], help="screenshot / HAR / console log (repeatable)")
    parser.add_argument("--log", default=str(ROOT / "logs" / "game.log"), help="log file to search")
    parser.add_argument("--base-url", default="http://localhost:8000")
    for field in ("title", "area", "severity", "requirement", "steps", "expected", "actual", "browser"):
        parser.add_argument(f"--{field}")
    args = parser.parse_args()

    print("🐞 New bug report  (Ctrl+C to cancel)\n")
    title = ask("Title, e.g. [UI] Rejected spin freezes the game", args.title)
    area = choose("Area", AREAS, args.area)
    severity = choose("Severity", SEVERITIES, args.severity)
    requirement = ask("Requirement broken (e.g. R9, or leave empty)", args.requirement) or "–"
    steps = ask("Steps to reproduce", args.steps, multiline=True)
    expected = ask("Expected result", args.expected)
    actual = ask("Actual result", args.actual)
    browser = ask("Browser (leave empty if API only)", args.browser) or "–"

    bug_id = next_bug_id()
    filename = f"{bug_id}-{slugify(title)}.md"
    logs = log_lines_for(Path(args.log), args.req)

    attachments = []
    if args.attach:
        folder = REPORTS / "evidence" / bug_id
        folder.mkdir(parents=True, exist_ok=True)
        for item in map(Path, args.attach):
            if item.exists():
                item = item.resolve()  # real upper/lower case: links on GitHub are case-sensitive
                shutil.copy2(item, folder / item.name)
                attachments.append(f"evidence/{bug_id}/{item.name}")
            else:
                print(f"⚠️  not found, skipped: {item}")

    evidence = "\n".join(
        f"![{Path(a).name}]({a})" if a.lower().endswith((".png", ".jpg", ".jpeg", ".gif")) else f"- [{Path(a).name}]({a})"
        for a in attachments) or "_none attached_"

    report = f"""# {bug_id}: {title}

| | |
|---|---|
| **Status** | 🆕 New |
| **Area** | {area} |
| **Severity** | {severity} |
| **Requirement** | {requirement} |
| **Environment** | {server_info(args.base_url)} · {browser} · {platform.system()} {platform.release()} |
| **Request IDs** | {", ".join(f"`{r}`" for r in args.req) or "–"} |

## Steps to reproduce
{numbered(steps)}

## Expected
{expected}

## Actual
{actual}

## Server log
{"Lines from `logs/game.log` for the request IDs above (timestamps removed)." if args.req else "Latest warnings and errors from `logs/game.log` (no request ID given, timestamps removed)."}
```text
{chr(10).join(logs) or "(no matching lines)"}
```

## Attachments
{evidence}

## History
- Reported
"""
    (REPORTS / filename).write_text(report, encoding="utf-8")
    add_to_index(bug_id, filename, title, area, severity, requirement)

    print(f"\n✅ Wrote docs/bug-reports/{filename}")
    print(f"   {len(logs)} log line(s), {len(attachments)} attachment(s), added to docs/bug-reports/README.md")


if __name__ == "__main__":
    main()
