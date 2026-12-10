"""Zero-shot DecisionScore models through the decisions API."""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from typing import Any

URL = "https://openrouter.ai/api/alpha/decisions"
MODELS = {
    "d1-ultra": "d1-ultra",
    "jev-1.13": "typesafe/jev-1.13",
}


def call(model: str, state: dict[str, Any], question: str, api_key: str) -> float:
    name = MODELS[model]
    body = json.dumps(
        {"model": name, "state": state, "questions": {"q": {"type": "noul", "instructions": question}}},
        ensure_ascii=False,
    ).encode("utf-8")
    request = urllib.request.Request(
        URL,
        data=body,
        method="POST",
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
    )
    last_error = "no attempt"
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                payload = json.loads(response.read().decode())
            value = (payload.get("answers") or {}).get("q", {}).get("noul")
            if not isinstance(value, (int, float)):
                raise RuntimeError("response did not contain P(Yes)")
            return float(value)
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace").replace(api_key, "")
            last_error = f"HTTP {exc.code}: {detail[:300]}"
            if exc.code not in {429, 500, 502, 503, 504} or attempt == 3:
                raise RuntimeError(last_error) from exc
        except RuntimeError:
            raise
        except Exception as exc:
            last_error = f"{type(exc).__name__}"
            if attempt == 3:
                raise RuntimeError(last_error) from exc
        time.sleep(min(30, 2 ** attempt))
    raise RuntimeError(last_error)


def api_key_from_env() -> str:
    key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if not key:
        raise RuntimeError("set OPENROUTER_API_KEY")
    return key
