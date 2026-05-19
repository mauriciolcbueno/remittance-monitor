"""
Flask dashboard — EUR→BRL remittance comparison.

Run: python3 app.py  (then open http://127.0.0.1:5050)
"""
from __future__ import annotations

from datetime import datetime, timezone

from flask import Flask, jsonify, render_template, request

import aggregator

app = Flask(__name__)

DEFAULT_AMOUNTS = [100, 500, 1000, 5000]


@app.route("/")
def index():
    try:
        custom = float(request.args.get("amount", "")) if request.args.get("amount") else None
    except ValueError:
        custom = None

    amounts = list(DEFAULT_AMOUNTS)
    if custom and custom not in amounts:
        amounts.insert(0, custom)

    tables = []
    for amt in amounts:
        result = aggregator.quote(amt)
        rows = [r for r in result["rows"] if r.get("provider") != "_errors"]
        errs = next((r["errors"] for r in result["rows"] if r.get("provider") == "_errors"), [])
        tables.append({
            "amount": amt,
            "rows": rows,
            "cached": result["cached"],
            "fetched_at": datetime.fromtimestamp(result["fetched_at"], tz=timezone.utc).strftime("%H:%M:%S UTC"),
            "errors": errs,
        })

    return render_template("index.html", tables=tables, custom=custom)


@app.route("/api/quote")
def api_quote():
    try:
        amount = float(request.args.get("amount", "1000"))
    except ValueError:
        return jsonify({"error": "invalid amount"}), 400
    return jsonify(aggregator.quote(amount))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5050, debug=True)
