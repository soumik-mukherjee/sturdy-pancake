# Mock BAP Client

Test the IES mock BPP running on GCP by sending beckn v2.0 requests
(select → init → confirm → status) and receiving real IES energy data.

## What's Inside

```
mock-bap-client/
├── bap_client.py         # BAP client script
├── requirements.txt      # Python dependencies
├── docker-compose.yml    # Local ONIX BAP (redis + onix-bap)
└── config/
    ├── bap.yaml                  # ONIX BAP adapter config
    ├── routing-BAPCaller.yaml    # Routes requests → GCP BPP
    └── routing-BAPReceiver.yaml  # Routes callbacks → your machine
```

## Quick Start (Webhook Mode — Recommended)

Run your own ONIX BAP locally. Callbacks arrive directly on your machine —
this is the real beckn architecture.

**Prerequisites:** Docker, Python 3.10–3.13

```bash
# 1. Start your local ONIX BAP
docker compose up -d

# 2. Install Python deps
pip install -r requirements.txt

# 3. Run all use cases
python bap_client.py --mode webhook --usecase all

# Or a single use case
python bap_client.py --mode webhook --usecase telemetry
```

That's it. The script starts a webhook server on port 9000, sends requests
through your local BAP to the GCP BPP, and receives callbacks with IES data.

### How It Works

```
Your machine                              GCP server
┌──────────────────────────┐              ┌─────────────────────┐
│ bap_client.py            │              │                     │
│   ↕ sends requests       │  beckn v2.0  │                     │
│ ONIX BAP (:8081)         │─────────────→│ ONIX BPP (:8082)    │
│   ↕ signs, validates     │              │   ↕                 │
│ callback server (:9000)  │←─────────────│ Mock BPP (:3002)    │
│   ↕ receives on_* data   │  on_* reply  │   ↕ IES data        │
└──────────────────────────┘              └─────────────────────┘
```

1. `bap_client.py` sends `select` to your local ONIX BAP (localhost:8081)
2. ONIX BAP signs the request and forwards to ONIX BPP on GCP (34.14.137.177:8082)
3. ONIX BPP validates and routes to Mock BPP
4. Mock BPP generates `on_select` response with IES data
5. Response travels back: Mock BPP → ONIX BPP → ONIX BAP → your machine (port 9000)
6. `bap_client.py` receives the callback and prints the data
7. Repeat for `init` → `confirm` → `status` (actual data arrives in `on_status`)

### Verify Local BAP Is Running

```bash
curl http://localhost:8081/health
```

### Pointing to a Different BPP Server

Edit `config/routing-BAPCaller.yaml` and change the target URL:

```yaml
target:
  url: "http://<your-bpp-ip>:8082/bpp/receiver"
```

Then restart: `docker compose restart onix-bap`

## Alternative: Poll Mode (No Docker Needed)

If you can't run Docker locally, use poll mode. This sends requests through
a shared BAP on GCP and polls the mock BPP's response store for results.

```bash
pip install -r requirements.txt
python bap_client.py --mode poll --usecase all
```

No local Docker, no webhook server — just Python.

## Use Cases

| Name | Description | Data |
|------|-------------|------|
| `telemetry` | AMI smart meter data | 15-min interval kWh readings |
| `arr` | Annual Revenue Requirement filings | 2 DISCOMs, 19 fiscal years |
| `tariff` | Tariff rate structures | Policies, programs, energy slabs |

## Lifecycle Enforcement

The mock BPP enforces the beckn lifecycle. You must follow the order:

```
select → init → confirm → status
```

- Skipping steps returns a NACK with a descriptive error
- Each transaction tracks which BAP started it
- `status` can be called multiple times after `confirm` (re-fetch)
- Calling `select` again resets the transaction

Inspect transaction state:

```bash
curl http://34.14.137.177:3002/api/transactions
curl http://34.14.137.177:3002/api/transactions/<txn_id>
```

## Requirements

- Python 3.10–3.13 (3.14 beta is **not** supported — FastAPI/pydantic don't work with it yet)
- Docker (for webhook mode only)
- Network access to `34.14.137.177` ports 8082 and 3002

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `docker compose up` fails on Mac M1/M2 | ONIX image is amd64 — Docker Desktop handles emulation automatically |
| `Connection refused` on port 8081 | Run `docker compose up -d` first |
| `Connection refused` on port 9000 | Make sure `bap_client.py` is running (it starts the webhook server) |
| Timeout waiting for callback | Check `docker compose logs onix-bap` for routing errors |
| Poll mode timeout | Check that GCP ports 8081/8082/3002 are reachable: `curl http://34.14.137.177:3002/api/health` |
