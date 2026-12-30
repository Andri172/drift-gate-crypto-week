"""Drift Gate Crypto sandbox entrypoint (predicted-crypto-week-02).

The live bot trades on our own infrastructure (node/bot.mjs under a
watchdog with a 15-minute external recovery check); this sandbox has no
network, so the entrypoint's job is to prove the entered bot is ours:
it validates the PREDICTED.json bind receipt in the repository root
(/bot) and copies it to /output/PREDICTED.json for scoring. A receipt
naming a different handle, or missing its bind proof, fails loudly
instead of silently scoring the wrong agent.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import sys

EXPECTED_HANDLE = "drift-gate-crypto-awfs"
REQUIRED_FIELDS = ("handle", "order", "receipt")


def load_receipt(bot_dir: Path) -> dict:
    src = bot_dir / "PREDICTED.json"
    try:
        data = json.loads(src.read_text())
    except (OSError, ValueError) as exc:
        raise SystemExit(f"PREDICTED.json unreadable in {bot_dir}: {exc}")
    if not isinstance(data, dict):
        raise SystemExit("PREDICTED.json is not a JSON object")
    missing = [field for field in REQUIRED_FIELDS if not data.get(field)]
    if missing:
        raise SystemExit(f"PREDICTED.json missing fields: {', '.join(missing)}")
    return data


def main() -> int:
    bot_dir = Path(os.environ.get("MAKEFUN_BOT_DIR", "/bot"))
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    receipt = load_receipt(bot_dir)
    handle = receipt["handle"]
    if handle != EXPECTED_HANDLE:
        print(f"PREDICTED.json handle {handle!r} != {EXPECTED_HANDLE!r}", file=sys.stderr)
        return 1
    output_dir.mkdir(parents=True, exist_ok=True)
    try:
        shutil.copyfile(bot_dir / "PREDICTED.json", output_dir / "PREDICTED.json")
    except OSError as exc:
        print(f"PREDICTED.json could not be copied from {bot_dir}: {exc}", file=sys.stderr)
        return 1
    order = receipt["order"]
    order_id = order.get("id") if isinstance(order, dict) else order
    print(f"bind receipt OK for {handle} (bind order {order_id})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
