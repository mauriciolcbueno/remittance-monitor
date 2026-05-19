"""
Wise's public comparison endpoint.
Single call returns Wise + ~9 competitors (Remitly, MoneyGram, OFX, PayPal,
Xoom, Skrill, BNP Paribas, Western Union, Instarem). Public, no auth.
"""
from __future__ import annotations

import requests

ENDPOINT = "https://api.wise.com/v3/comparisons/"
TIMEOUT = 8


def fetch(send_amount: float, source: str = "EUR", target: str = "BRL") -> list[dict]:
    params = {
        "sourceCurrency": source,
        "targetCurrency": target,
        "sendAmount": send_amount,
    }
    resp = requests.get(ENDPOINT, params=params, timeout=TIMEOUT)
    resp.raise_for_status()
    data = resp.json()

    out: list[dict] = []
    for p in data.get("providers", []):
        quotes = p.get("quotes") or []
        if not quotes:
            continue
        # The endpoint returns multiple quotes per provider for different source
        # countries — keep the best (highest received amount).
        best = max(quotes, key=lambda q: q.get("receivedAmount") or 0)
        out.append({
            "provider": p["name"],
            "type": p.get("type", ""),
            "fee_eur": float(best.get("fee") or 0),
            "rate": float(best.get("rate") or 0),
            "received_brl": float(best.get("receivedAmount") or 0),
            "source_country": best.get("sourceCountry") or "",
            "collected_at": best.get("dateCollected", ""),
            "via": "wise_comparison",
        })
    return out
