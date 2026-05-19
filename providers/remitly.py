"""
Remitly's calculator API. Public, no auth. Returns base rate, promotional
rate (new customers only), IOF, fees, and pay-out estimates (DEBIT vs PIX).
"""
from __future__ import annotations

import requests

ENDPOINT = "https://api.remitly.io/v3/calculator/estimate"
TIMEOUT = 8

# Remitly uses ISO 3166-1 alpha-3 country codes. EUR has many source countries;
# Spain (ESP) is a representative one and what their main EU site defaults to.
DEFAULT_CONDUIT = "ESP:EUR-BRA:BRL"


def fetch(send_amount: float, conduit: str = DEFAULT_CONDUIT) -> list[dict]:
    params = {
        "conduit": conduit,
        "anchor": "SEND",
        "amount": send_amount,
        "purpose": "OTHER",
        "customer_segment": "UNRECOGNIZED",
        "strict_promo": "false",
    }
    resp = requests.get(
        ENDPOINT,
        params=params,
        timeout=TIMEOUT,
        headers={"Accept": "application/json", "User-Agent": "Mozilla/5.0"},
    )
    resp.raise_for_status()
    data = resp.json()

    out: list[dict] = []
    main = data.get("estimate") or {}
    main_payout = main.get("pay_out_method") or "BANK"
    out.append(_to_row(main, label_suffix=main_payout, promo=True))

    # Other pay-out methods (typically PIX) live under pay_out_price_estimates
    others = (data.get("pay_out_price_estimates") or {}).get("estimates") or []
    seen = {main_payout}
    for est in others:
        method = est.get("pay_out_method") or ""
        if method and method not in seen:
            out.append(_to_row(est, label_suffix=method, promo=True))
            seen.add(method)

    return out


def _to_row(est: dict, label_suffix: str, promo: bool) -> dict:
    rate = float(est.get("exchange_rate", {}).get("promotional_exchange_rate") or 0) if promo else 0.0
    if not rate:
        rate = float(est.get("exchange_rate", {}).get("base_rate") or 0)
    return {
        "provider": f"Remitly ({label_suffix})",
        "type": "moneyTransferProvider",
        "fee_eur": float(est.get("fee", {}).get("total_fee_amount") or 0),
        "rate": rate,
        "received_brl": float(est.get("receive_amount") or 0),
        "source_country": (est.get("conduit") or {}).get("source_country", ""),
        "collected_at": "",  # endpoint doesn't return timestamp
        "iof_brl": _iof(est),
        "via": "remitly_direct",
    }


def _iof(est: dict) -> float:
    for tax in est.get("tax_details") or []:
        if tax.get("type") == "IOF":
            return float(tax.get("amount") or 0)
    return 0.0
