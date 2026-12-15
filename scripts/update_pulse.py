"""Update live repository pulse metadata and the appended README pulse block.

Preserves all existing README.md content above <!-- PULSE:START --> untouched.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README_PATH = ROOT / "README.md"
PULSE_PATH = ROOT / "status" / "pulse.json"

START_MARKER = "<!-- PULSE:START -->"
END_MARKER = "<!-- PULSE:END -->"

ROTATING_STATUSES = [
    "Shipping fast, secure code",
    "Exploring AI, automation & web systems",
    "Building in public with TypeScript & Python",
    "Polishing workflows & developer tooling",
    "Automating profile telemetry via GitHub Actions",
]


def load_previous_count() -> int:
    if not PULSE_PATH.is_file():
        return 0
    try:
        data = json.loads(PULSE_PATH.read_text(encoding="utf-8"))
        return int(data.get("update_count", 0))
    except (ValueError, TypeError, json.JSONDecodeError):
        return 0


def update_pulse() -> dict:
    now = datetime.now(timezone.utc)
    timestamp = now.strftime("%Y-%m-%d %H:%M:%S UTC")
    count = load_previous_count() + 1
    status_line = ROTATING_STATUSES[(count - 1) % len(ROTATING_STATUSES)]

    payload = {
        "update_count": count,
        "last_updated_utc": timestamp,
        "status": status_line,
    }

    PULSE_PATH.parent.mkdir(parents=True, exist_ok=True)
    PULSE_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


def update_readme(payload: dict) -> None:
    text = README_PATH.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in text else "\n"
    block = (
        f"{START_MARKER}{nl}"
        f'<div align="center">{nl}{nl}'
        f"<sub>⚡ Auto-Pulse #{payload['update_count']} · {payload['status']} · Last updated: `{payload['last_updated_utc']}`</sub>{nl}{nl}"
        f"</div>{nl}"
        f"{END_MARKER}"
    )

    if START_MARKER in text and END_MARKER in text:
        before, rest = text.split(START_MARKER, 1)
        _, after = rest.split(END_MARKER, 1)
        updated = before + block + after
    else:
        base = text.rstrip("\r\n")
        updated = f"{base}{nl}{nl}{block}{nl}"

    README_PATH.write_bytes(updated.encode("utf-8"))


if __name__ == "__main__":
    info = update_pulse()
    update_readme(info)
    print(f"Updated pulse #{info['update_count']} at {info['last_updated_utc']}")
