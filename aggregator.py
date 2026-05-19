"""
Fan-out to every provider, normalize results, cache briefly.
"""
from __future__ import annotations

import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Lock

from providers import wise_comparison, remitly, remessa_online

CACHE_TTL_SECONDS = 45
_cache: dict[float, tuple[float, list[dict]]] = {}
_cache_lock = Lock()


def quote(send_amount: float) -> dict:
    send_amount = round(float(send_amount), 2)
    now = time.time()

    with _cache_lock:
        cached = _cache.get(send_amount)
        if cached and now - cached[0] < CACHE_TTL_SECONDS:
            return {
                "send_amount_eur": send_amount,
                "fetched_at": cached[0],
                "cached": True,
                "rows": cached[1],
            }

    rows = _fetch_all(send_amount)
    rows.sort(key=lambda r: r["received_brl"], reverse=True)

    with _cache_lock:
        _cache[send_amount] = (now, rows)

    return {
        "send_amount_eur": send_amount,
        "fetched_at": now,
        "cached": False,
        "rows": rows,
    }


def _fetch_all(send_amount: float) -> list[dict]:
    tasks = {
        "wise_comparison": lambda: wise_comparison.fetch(send_amount),
        "remitly": lambda: remitly.fetch(send_amount),
        "remessa_online": lambda: remessa_online.fetch(send_amount),
    }
    rows: list[dict] = []
    errors: list[str] = []
    with ThreadPoolExecutor(max_workers=len(tasks)) as ex:
        futures = {ex.submit(fn): name for name, fn in tasks.items()}
        for fut in as_completed(futures):
            name = futures[fut]
            try:
                rows.extend(fut.result())
            except Exception as e:
                errors.append(f"{name}: {e!r}")

    # When the Wise comparison and the direct Remitly call both return Remitly,
    # prefer the direct one (richer data — PIX, promo rate, IOF).
    if any(r["via"] == "remitly_direct" for r in rows):
        rows = [r for r in rows if not (r["provider"] == "Remitly" and r["via"] == "wise_comparison")]

    for r in rows:
        r["effective_rate"] = (r["received_brl"] / send_amount) if send_amount else 0.0

    if errors:
        rows.append({
            "provider": "_errors",
            "type": "_meta",
            "fee_eur": 0,
            "rate": 0,
            "received_brl": 0,
            "effective_rate": 0,
            "errors": errors,
            "via": "meta",
        })
    return rows
