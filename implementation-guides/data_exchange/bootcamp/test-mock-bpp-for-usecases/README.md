# IES Data Exchange Bootcamp - BAP Client

Test the IES mock BPP endpoints running on the shared GCP server.
Sends beckn v2.0 requests (select/init/confirm/status) and retrieves actual IES energy data.

## Quick Start

```bash
pip install -r requirements.txt

# Run all 3 use cases (telemetry, ARR filings, tariff policies)
python bap_client.py --mode poll \
  --bap-url http://34.14.137.177:8081/bap/caller \
  --mock-bpp-url http://34.14.137.177:3002 \
  --usecase all

# Run a single use case
python bap_client.py --mode poll \
  --bap-url http://34.14.137.177:8081/bap/caller \
  --mock-bpp-url http://34.14.137.177:3002 \
  --usecase telemetry
```

## Use Cases

| Name | Description |
|------|-------------|
| `telemetry` | AMI smart meter data (15-min interval readings) |
| `arr` | Annual Revenue Requirement filings |
| `tariff` | Tariff rate structures and energy programs |

## How It Works

```
Your script → ONIX BAP (GCP) → ONIX BPP (GCP) → Mock BPP (GCP)
                                                       │
              script polls for response ←──────────────┘
```

1. Script sends `select` to ONIX BAP on GCP
2. ONIX BAP signs, validates, and forwards to ONIX BPP → mock BPP
3. Mock BPP generates an `on_select` response with IES data and stores it
4. Script polls mock BPP's `/api/responses` store and prints the data
5. Repeat for `init` → `confirm` → `status` (actual data arrives in `on_status`)

The script uses **poll mode** — it queries the mock BPP's response store directly. This means your machine doesn't need to be publicly reachable, no tunnels or reverse proxies needed, and multiple participants can test concurrently without interfering with each other.

## Requirements

- Python 3.10+
- Network access to `34.14.137.177` ports 8081 and 3002
