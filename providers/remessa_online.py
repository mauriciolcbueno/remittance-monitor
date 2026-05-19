"""
Remessa Online — TODO.

Their simulator-api (simulator-api.remessaonline.com.br) requires an auth
token (returns SIMGLO0005 'Falha de autenticação' without it). The token is
not exposed in the public HTML — it appears to be fetched dynamically by
their Next.js app.

Options to implement later:
  1. Use Playwright to open the page and intercept the auth call to grab the
     short-lived bearer token, then replay the simulation request.
  2. Headless scrape the rendered quote widget on their /cotacao-euro page.
  3. Reach out for an official API key (they have a B2B program).

For now this provider returns an empty list so the rest of the dashboard
still works.
"""
from __future__ import annotations


def fetch(send_amount: float) -> list[dict]:
    return []


AVAILABLE = False
