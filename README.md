# Remittance Monitor — EUR → BRL

Compara taxas de remessa em tempo real (Wise, Remitly, Western Union, MoneyGram, Instarem, BNP Paribas, PayPal, Xoom, Skrill, OFX) puxando direto das APIs públicas.

## Rodar local

```bash
pip install -r requirements.txt
python app.py
# abre http://127.0.0.1:5050
```

## Deploy no Render

1. Faça push deste repo pro GitHub.
2. Acesse https://render.com → **New +** → **Web Service**.
3. Conecte sua conta do GitHub e selecione este repositório.
4. O Render lê o `render.yaml` automaticamente. Confirme:
   - Runtime: Python
   - Build: `pip install -r requirements.txt`
   - Start: `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --timeout 30`
   - Plan: Free
5. **Create Web Service** → aguarda ~2 min → URL pública `https://remittance-monitor-XXXX.onrender.com`.

Free tier dorme após 15 min sem tráfego (cold start de ~30s ao acordar).

## Arquitetura

- `app.py` — Flask, renderiza HTML server-side
- `aggregator.py` — fan-out paralelo aos providers + cache de 45s in-memory
- `providers/wise_comparison.py` — endpoint público da Wise que retorna 10 providers
- `providers/remitly.py` — API direta da Remitly (inclui PIX e cotação promocional)
- `providers/remessa_online.py` — TODO (auth dinâmico, plano documentado no arquivo)

## API JSON

```bash
curl http://localhost:5050/api/quote?amount=1000
```
