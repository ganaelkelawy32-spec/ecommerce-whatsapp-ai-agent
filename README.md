# Autonomous WhatsApp AI Agent for E-Commerce

Graduation project for CodeMZ — FastAPI + SQLite + Gemini function calling + optional Neonize WhatsApp ingress.

## What is included

- `backend/`: starter FastAPI store API with categories, products, carts and orders.
- `tools.py`: the required ten typed, documented tools. Every tool calls the real backend; no mock prices or inventory.
- `agent.py`: Gemini `v1beta` agent with per-phone memory and a multi-tool loop (up to eight tool rounds in one customer turn).
- `bot.py`: optional Neonize WhatsApp adapter. It is deliberately separated from the deterministic business layer.
- `simulate_chat.py`: interactive local terminal simulator for demos and grading.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Put GEMINI_API_KEY in .env for the agent/simulator
```

## Run the store backend

```bash
cd backend
python seed_data.py
uvicorn main:app --reload --port 8000
```

Swagger is available at `http://127.0.0.1:8000/docs`.

## Run the simulator

In a second terminal from the repository root:

```bash
source .venv/bin/activate
python simulate_chat.py
```

Try one compound request such as:

> مساء الخير، ابحثي عن Mechanical Keyboard وWireless Gaming Mouse، أضيفي واحدًا من كل نوع للسلة، ثم اعملي checkout إلى القاهرة - المعادي.

The agent must query live product/stock data, add both products, and checkout in the same response cycle. If the backend rejects a request (empty cart, insufficient stock, unknown order), the error is returned to Gemini and the customer receives a safe response instead of invented data.

## Run Neonize WhatsApp ingress

Neonize login/session behavior depends on the installed version and WhatsApp account. After installing dependencies and configuring the session:

```bash
python bot.py
```

Scan the QR code in the terminal. Do not commit the generated session directory or credentials.

## API notes

Checkout accepts `customer_name`, optional `customer_phone`, and `shipping_address`. Cancelling an active order restores its item quantities to product stock. The backend remains the source of truth for all prices, inventory and order status.

## Security and grading notes

- Never commit `.env`, API keys, WhatsApp sessions, or SQLite runtime files.
- Gemini is configured with `api_version="v1beta"` as required by the brief.
- Customer sessions are keyed by the WhatsApp sender id.
- Tool functions use type hints/docstrings and call real HTTP endpoints.
- Run `python -m compileall .` before submission.

## Demo checklist

1. Start FastAPI and seed the database.
2. Start the simulator or Neonize bot.
3. Send one Arabic or English compound request with search + add-to-cart + checkout.
4. Open `/docs` or query `/products` to show inventory was deducted.
5. Track or cancel the order and show stock restoration after cancellation.
