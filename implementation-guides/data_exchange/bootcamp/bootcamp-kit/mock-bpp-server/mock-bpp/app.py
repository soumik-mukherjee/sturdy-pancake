"""
Mock BPP for IES Bootcamp — handles 3 use cases:
  1. Meter Telemetry (AMISP role)     → serves IES_Report data
  2. ARR Filing (DISCOM role)         → serves IES_ARR_Filing data
  3. Tariff Policy (Policy Provider)  → serves IES_Policy + IES_Program data

Receives beckn requests from ONIX BPP adapter, builds on_* responses
with IES bootcamp test data, and sends them back through ONIX BPP caller.

Maintains in-memory transaction state for lifecycle enforcement.
"""

import json
import uuid
import copy
import logging
import os
from datetime import datetime, timezone
from pathlib import Path

import httpx
from fastapi import FastAPI, Request

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("mock-bpp")

app = FastAPI(title="IES Bootcamp Mock BPP")

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
BPP_CALLER_URL = os.getenv("BPP_CALLER_URL", "http://onix-bpp:8082/bpp/caller")
DATA_DIR = Path(os.getenv("DATA_DIR", "/data/bootcamp"))

DATASET_SCHEMA_URL = "https://raw.githubusercontent.com/beckn/DDM/main/specification/schema/DatasetItem/v1/context.jsonld"
IES_CORE_CONTEXT = "https://raw.githubusercontent.com/beckn/DEG/ies-specs/specification/external/schema/ies/core/context.jsonld"
IES_ARR_CONTEXT = "https://raw.githubusercontent.com/beckn/DEG/ies-specs/specification/external/schema/ies/arr/context.jsonld"
ORG_CONTEXT = "https://raw.githubusercontent.com/beckn/schemas/refs/heads/main/schema/Organization/v2.0/context.jsonld"
PRICE_CONTEXT = "https://raw.githubusercontent.com/beckn/schemas/refs/heads/main/schema/PriceSpecification/v2.1/context.jsonld"
PAYMENT_CONTEXT = "https://raw.githubusercontent.com/beckn/schemas/refs/heads/main/schema/Payment/v2.0/context.jsonld"

# Maximum number of telemetry resources to include inline (full chunks are ~3MB)
TELEMETRY_SAMPLE_RESOURCES = 3

# ---------------------------------------------------------------------------
# Data catalog definition
# ---------------------------------------------------------------------------
CATALOG = {
    "telemetry": {
        "id": "ds-ies-meter-telemetry",
        "name": "AMI Meter Telemetry — 15-min Interval Readings",
        "short_desc": "Smart meter kWh readings for 100 resources across residential and commercial programs",
        "temporal_coverage": "2024-04-15/2024-07-13",
        "record_count": "100 resources x 8760 intervals",
        "file": "telemetry_chunk_1.jsonld",
        "ies_context": IES_CORE_CONTEXT,
        "ies_type": "IES_Report",
        "provider_id": "amisp-intelligrid-001",
        "provider_name": "IntelliGrid AMI Services (Mock AMISP)",
    },
    "arr-filings": {
        "id": "ds-ies-arr-filings",
        "name": "ARR Filings — Regulatory Revenue Requirement Data",
        "short_desc": "Aggregate Revenue Requirement filings from 2 DISCOMs (MYT + Historical)",
        "temporal_coverage": "2011/2029",
        "record_count": "2 filings, 19 fiscal years, 245 line items",
        "file": "arr_filings.jsonld",
        "ies_context": IES_ARR_CONTEXT,
        "ies_type": "IES_ARR_Filing",
        "provider_id": "discom-xxdcl-001",
        "provider_name": "Alpha State DISCOM (Mock Filing Provider)",
    },
    "tariff-policy": {
        "id": "ds-ies-tariff-policies",
        "name": "Tariff Policies — Machine-Readable Rate Structures",
        "short_desc": "Residential telescopic and commercial ToD tariff policies with energy slabs and surcharges",
        "temporal_coverage": "2024/2025",
        "record_count": "2 policies, 2 programs",
        "file": "policies.jsonld",
        "ies_context": IES_CORE_CONTEXT,
        "ies_type": "IES_Policy",
        "provider_id": "serc-policy-provider-001",
        "provider_name": "Regulatory Policy Publisher (Mock SERC)",
    },
}

# ---------------------------------------------------------------------------
# Lifecycle state machine
# ---------------------------------------------------------------------------
# Valid transitions: select always allowed, then init→confirm→status in order.
LIFECYCLE_ORDER = ["SELECTED", "INITIALIZED", "CONFIRMED", "DELIVERED"]

# What state is required before each action can proceed?
REQUIRED_STATE = {
    "select":  None,           # always allowed — creates or resets txn
    "init":    "SELECTED",     # must have done select first
    "confirm": "INITIALIZED",  # must have done init first
    "status":  "CONFIRMED",    # must have done confirm first (also allows DELIVERED for re-fetch)
}

# ---------------------------------------------------------------------------
# In-memory state
# ---------------------------------------------------------------------------
# transactions[transactionId] = {
#   "state": str,
#   "bap_id": str,
#   "dataset_id": str,
#   "contract_id": str,
#   "history": [{"action": str, "state": str, "timestamp": str}, ...],
#   "created_at": str,
#   "updated_at": str,
# }
transactions: dict[str, dict] = {}

# sent_responses[transactionId] = [{"action": "on_select", "payload": {...}, "sent_at": str}, ...]
sent_responses: dict[str, list] = {}


def _check_lifecycle(action: str, txn_id: str, bap_id: str) -> str | None:
    """Check if the action is allowed given current transaction state.
    Returns an error message if not allowed, None if OK."""
    required = REQUIRED_STATE.get(action)
    if required is None:
        return None  # select is always allowed

    txn = transactions.get(txn_id)
    if txn is None:
        return (
            f"No transaction found for {txn_id}. "
            f"You must call 'select' first to start a transaction."
        )

    # Verify same BAP
    if txn["bap_id"] != bap_id:
        return (
            f"Transaction {txn_id} belongs to BAP '{txn['bap_id']}', "
            f"but this request is from '{bap_id}'. "
            f"Each BAP must use its own transaction."
        )

    current = txn["state"]

    # status is allowed on CONFIRMED or DELIVERED (re-fetch)
    if action == "status" and current in ("CONFIRMED", "DELIVERED"):
        return None

    if current != required:
        current_idx = LIFECYCLE_ORDER.index(current) if current in LIFECYCLE_ORDER else -1
        required_idx = LIFECYCLE_ORDER.index(required)
        if current_idx < required_idx:
            return (
                f"Cannot call '{action}' — transaction is in state '{current}'. "
                f"You must call '{_action_for_state(required)}' first. "
                f"Lifecycle: select → init → confirm → status"
            )
        else:
            # Already past this step
            return (
                f"Transaction already past '{action}' stage (current state: '{current}'). "
                f"Call 'select' again to start a new transaction."
            )

    return None


def _action_for_state(state: str) -> str:
    """Map a required state back to the action that produces it."""
    return {"SELECTED": "select", "INITIALIZED": "init", "CONFIRMED": "confirm"}.get(state, state)


def _advance_state(txn_id: str, new_state: str, bap_id: str, ds_id: str, contract_id: str, action: str):
    """Create or update transaction state."""
    now = _now()
    if txn_id in transactions:
        txn = transactions[txn_id]
        txn["state"] = new_state
        txn["updated_at"] = now
        txn["history"].append({"action": action, "state": new_state, "timestamp": now})
        # Update dataset if re-selecting
        if action == "select":
            txn["dataset_id"] = ds_id
            txn["contract_id"] = contract_id
    else:
        transactions[txn_id] = {
            "state": new_state,
            "bap_id": bap_id,
            "dataset_id": ds_id,
            "contract_id": contract_id,
            "created_at": now,
            "updated_at": now,
            "history": [{"action": action, "state": new_state, "timestamp": now}],
        }

# ---------------------------------------------------------------------------
# Load test data at startup
# ---------------------------------------------------------------------------
datasets: dict[str, dict] = {}


def _load_json(path: Path):
    if path.exists():
        with open(path) as f:
            return json.load(f)
    log.warning("Data file not found: %s", path)
    return None


@app.on_event("startup")
def load_data():
    for ds_id, meta in CATALOG.items():
        data = _load_json(DATA_DIR / meta["file"])
        datasets[ds_id] = data
        status = f"loaded ({len(json.dumps(data)) // 1024}KB)" if data else "MISSING"
        log.info("Dataset %-20s %s", ds_id, status)

    # Also load programs (needed for tariff policy context)
    programs = _load_json(DATA_DIR / "programs.jsonld")
    if programs:
        datasets["programs"] = programs
        log.info("Dataset %-20s loaded (%d programs)", "programs", len(programs))


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _msg_id():
    return str(uuid.uuid4())


def _flip_ctx(ctx: dict, action: str, ies_context: str | None = None) -> dict:
    out = {**ctx, "action": action, "messageId": _msg_id(), "timestamp": _now()}
    schema_contexts = [DATASET_SCHEMA_URL]
    if ies_context and ies_context not in schema_contexts:
        schema_contexts.append(ies_context)
    out["schemaContext"] = schema_contexts
    return out


def _ack():
    return {"message": {"ack": {"status": "ACK"}}}


def _nack(msg: str):
    return {"message": {"ack": {"status": "NACK"}, "error": {"code": "Bad Request", "message": msg}}}


def _strip_context(obj):
    """Remove @context from nested IES data to avoid ONIX domain validation errors."""
    if isinstance(obj, dict):
        return {k: _strip_context(v) for k, v in obj.items() if k != "@context"}
    if isinstance(obj, list):
        return [_strip_context(item) for item in obj]
    return obj


async def _send_response(payload: dict):
    action = payload["context"]["action"]
    txn_id = payload["context"].get("transactionId", "?")
    url = f"{BPP_CALLER_URL}/{action}"

    # Store the response for polling via /api/responses
    sent_responses.setdefault(txn_id, []).append({
        "action": action,
        "payload": payload,
        "sent_at": _now(),
    })

    try:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.post(url, json=payload)
            log.info("-> BPP caller %s status=%s", action, resp.status_code)
            if resp.status_code >= 400:
                log.error("   Error: %s", resp.text[:500])
    except Exception as e:
        log.error("Failed to send %s: %s", action, e)


# ---------------------------------------------------------------------------
# Dataset detection
# ---------------------------------------------------------------------------

def _detect_dataset(incoming: dict) -> str:
    """Determine which dataset is being requested from resource IDs/names."""
    try:
        commitments = incoming["message"]["contract"].get("commitments", [])
        for c in commitments:
            for r in c.get("resources", []):
                rid = r.get("id", "").lower()
                name = r.get("descriptor", {}).get("name", "").lower()
                text = rid + " " + name

                if any(kw in text for kw in ["telemetry", "meter", "ami", "report", "usage"]):
                    return "telemetry"
                if any(kw in text for kw in ["arr", "revenue", "filing", "regulatory"]):
                    return "arr-filings"
                if any(kw in text for kw in ["tariff", "policy", "rate", "slab", "tod"]):
                    return "tariff-policy"

                # Check against catalog IDs
                for ds_id in CATALOG:
                    if CATALOG[ds_id]["id"] in rid:
                        return ds_id
    except (KeyError, TypeError):
        pass
    return "telemetry"  # default


def _extract_buyer(incoming: dict) -> dict:
    try:
        for p in incoming["message"]["contract"].get("participants", []):
            role = p.get("participantAttributes", {}).get("organizationAttributes", {}).get("role", "")
            if role == "BUYER":
                return p
        participants = incoming["message"]["contract"].get("participants", [])
        if participants:
            return participants[-1]
    except (KeyError, TypeError):
        pass
    return {
        "id": "bootcamp-participant",
        "descriptor": {"name": "Bootcamp Participant"},
        "participantAttributes": {
            "@context": ORG_CONTEXT, "@type": "Organization",
            "id": "bootcamp-participant", "name": "Bootcamp Participant",
        },
    }


def _provider(ds_id: str) -> dict:
    meta = CATALOG.get(ds_id, CATALOG["telemetry"])
    return {
        "id": meta["provider_id"],
        "descriptor": {"name": meta["provider_name"]},
        "participantAttributes": {
            "@context": ORG_CONTEXT, "@type": "Organization",
            "id": meta["provider_id"], "name": meta["provider_name"],
            "organizationAttributes": {"role": "SELLER"},
        },
    }


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.post("/api/webhook/{action_path}")
@app.post("/api/webhook")
async def webhook(request: Request, action_path: str | None = None):
    body = await request.json()
    action = body.get("context", {}).get("action") or action_path or "unknown"
    txn_id = body.get("context", {}).get("transactionId", "?")
    log.info("<- %s txn=%s", action, txn_id)

    handler = {
        "select": handle_select,
        "init": handle_init,
        "confirm": handle_confirm,
        "status": handle_status,
    }.get(action)

    if handler:
        return await handler(body)

    log.warning("No handler for action=%s", action)
    return _ack()


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "service": "ies-bootcamp-mock-bpp",
        "datasets": {ds_id: datasets.get(ds_id) is not None for ds_id in CATALOG},
        "active_transactions": len(transactions),
    }


@app.get("/api/transactions")
def list_transactions():
    """List all transactions with their current state."""
    return {
        "count": len(transactions),
        "transactions": {
            txn_id: {
                "state": txn["state"],
                "bap_id": txn["bap_id"],
                "dataset_id": txn["dataset_id"],
                "created_at": txn["created_at"],
                "updated_at": txn["updated_at"],
            }
            for txn_id, txn in transactions.items()
        },
    }


@app.get("/api/transactions/{txn_id}")
def get_transaction(txn_id: str):
    """Get full detail for a single transaction including lifecycle history."""
    txn = transactions.get(txn_id)
    if not txn:
        return {"error": f"Transaction {txn_id} not found", "hint": "Call 'select' first to create a transaction."}
    return {"transactionId": txn_id, **txn}


@app.get("/api/responses/{txn_id}")
def get_responses(txn_id: str, action: str | None = None):
    """Retrieve on_* responses sent for a transaction. Poll this after sending requests."""
    entries = sent_responses.get(txn_id, [])
    if action:
        entries = [e for e in entries if e["action"] == action]
    return {"transactionId": txn_id, "count": len(entries), "responses": entries}


@app.get("/api/responses")
def list_all_responses():
    """List all transactions that have stored responses."""
    return {
        "transactions": {
            txn_id: [e["action"] for e in entries]
            for txn_id, entries in sent_responses.items()
        }
    }


# ---------------------------------------------------------------------------
# on_select — return catalog of available datasets
# ---------------------------------------------------------------------------

async def handle_select(incoming: dict):
    # on_select returns full catalog, so include both IES schema contexts
    ctx = _flip_ctx(incoming["context"], "on_select", IES_CORE_CONTEXT)
    ctx["schemaContext"].append(IES_ARR_CONTEXT)
    txn_id = incoming["context"]["transactionId"]
    bap_id = incoming["context"].get("bapId", "unknown")
    ds_id = _detect_dataset(incoming)
    contract_id = incoming.get("message", {}).get("contract", {}).get("id", str(uuid.uuid4()))

    # select always allowed — creates or resets transaction
    _advance_state(txn_id, "SELECTED", bap_id, ds_id, contract_id, "select")
    log.info("  txn %s: SELECTED (bap=%s, dataset=%s)", txn_id[:12], bap_id, ds_id)

    # Build commitments for ALL available datasets (catalog)
    commitments = []
    for cid, meta in CATALOG.items():
        if datasets.get(cid) is None:
            continue
        commitments.append({
            "id": f"commitment-{cid}",
            "status": {"descriptor": {"code": "DRAFT"}},
            "resources": [{
                "id": meta["id"],
                "descriptor": {"name": meta["name"], "shortDesc": meta["short_desc"]},
                "quantity": {"unitText": meta["record_count"], "unitCode": "EA", "value": "1"},
            }],
            "offer": {
                "id": f"offer-{cid}-inline",
                "descriptor": {"name": f"Inline Delivery — {meta['name']}"},
                "resourceIds": [meta["id"]],
            },
            "commitmentAttributes": {
                "@context": [DATASET_SCHEMA_URL, meta["ies_context"]],
                "@type": "DatasetItem",
                "schema:identifier": meta["id"],
                "schema:name": meta["name"],
                "schema:temporalCoverage": meta["temporal_coverage"],
                "dataset:accessMethod": "INLINE",
                "ies:schemaType": meta["ies_type"],
                "ies:schemaContext": meta["ies_context"],
            },
        })

    response = {
        "context": ctx,
        "message": {
            "contract": {
                "id": contract_id,
                "descriptor": {
                    "name": "IES Bootcamp Data Exchange",
                    "shortDesc": "Available datasets from IES Bootcamp Mock BPP",
                },
                "status": {"code": "DRAFT"},
                "commitments": commitments,
                "consideration": [{
                    "id": "consideration-bootcamp-free",
                    "status": {"code": "ACTIVE"},
                    "considerationAttributes": {
                        "@context": PRICE_CONTEXT,
                        "@type": "PriceSpecification",
                        "currency": "INR", "value": 0,
                        "description": "Bootcamp — free access",
                    },
                }],
                "participants": [_provider(ds_id), _extract_buyer(incoming)],
                "performance": [],
                "settlements": [],
            }
        },
    }

    await _send_response(response)
    return _ack()


# ---------------------------------------------------------------------------
# on_init — activate contract
# ---------------------------------------------------------------------------

async def handle_init(incoming: dict):
    txn_id = incoming["context"]["transactionId"]
    bap_id = incoming["context"].get("bapId", "unknown")

    # Enforce lifecycle: must have done select first
    err = _check_lifecycle("init", txn_id, bap_id)
    if err:
        log.warning("  txn %s: init REJECTED — %s", txn_id[:12], err)
        return _nack(err)

    ds_id = transactions[txn_id]["dataset_id"]
    meta = CATALOG.get(ds_id, CATALOG["telemetry"])
    ctx = _flip_ctx(incoming["context"], "on_init", meta["ies_context"])
    contract_id = incoming.get("message", {}).get("contract", {}).get("id", transactions[txn_id]["contract_id"])
    _advance_state(txn_id, "INITIALIZED", bap_id, ds_id, contract_id, "init")
    log.info("  txn %s: INITIALIZED", txn_id[:12])

    contract = copy.deepcopy(incoming.get("message", {}).get("contract", {}))
    contract["status"] = {"code": "ACTIVE"}
    for c in contract.get("commitments", []):
        c["status"] = {"descriptor": {"code": "ACTIVE"}}

    response = {"context": ctx, "message": {"contract": contract}}
    await _send_response(response)
    return _ack()


# ---------------------------------------------------------------------------
# on_confirm — lock contract
# ---------------------------------------------------------------------------

async def handle_confirm(incoming: dict):
    txn_id = incoming["context"]["transactionId"]
    bap_id = incoming["context"].get("bapId", "unknown")

    # Enforce lifecycle: must have done init first
    err = _check_lifecycle("confirm", txn_id, bap_id)
    if err:
        log.warning("  txn %s: confirm REJECTED — %s", txn_id[:12], err)
        return _nack(err)

    ds_id = transactions[txn_id]["dataset_id"]
    meta = CATALOG.get(ds_id, CATALOG["telemetry"])
    ctx = _flip_ctx(incoming["context"], "on_confirm", meta["ies_context"])
    contract_id = incoming.get("message", {}).get("contract", {}).get("id", transactions[txn_id]["contract_id"])
    _advance_state(txn_id, "CONFIRMED", bap_id, ds_id, contract_id, "confirm")
    log.info("  txn %s: CONFIRMED", txn_id[:12])

    contract = copy.deepcopy(incoming.get("message", {}).get("contract", {}))
    contract["status"] = {"code": "ACTIVE"}
    for c in contract.get("commitments", []):
        c["status"] = {"descriptor": {"code": "ACTIVE"}}

    response = {"context": ctx, "message": {"contract": contract}}
    await _send_response(response)
    return _ack()


# ---------------------------------------------------------------------------
# on_status — deliver actual data
# ---------------------------------------------------------------------------

async def handle_status(incoming: dict):
    txn_id = incoming["context"]["transactionId"]
    bap_id = incoming["context"].get("bapId", "unknown")
    contract_id = incoming.get("message", {}).get("contract", {}).get("id", str(uuid.uuid4()))

    # Enforce lifecycle: must have done confirm first
    err = _check_lifecycle("status", txn_id, bap_id)
    if err:
        log.warning("  txn %s: status REJECTED — %s", txn_id[:12], err)
        return _nack(err)

    ds_id = transactions[txn_id]["dataset_id"]
    meta = CATALOG.get(ds_id, CATALOG["telemetry"])
    ctx = _flip_ctx(incoming["context"], "on_status", meta["ies_context"])
    _advance_state(txn_id, "DELIVERED", bap_id, ds_id, contract_id, "status")
    log.info("  txn %s: DELIVERED (dataset=%s)", txn_id[:12], ds_id)

    meta = CATALOG.get(ds_id, CATALOG["telemetry"])
    data = datasets.get(ds_id)

    if data is None:
        response = {
            "context": ctx,
            "message": {
                "contract": {
                    "id": contract_id,
                    "status": {"code": "ACTIVE"},
                    "commitments": [{
                        "id": f"commitment-{ds_id}",
                        "status": {"descriptor": {"code": "ACTIVE", "name": "Data not available"}},
                    }],
                    "performance": [],
                }
            },
        }
        await _send_response(response)
        return _ack()

    # Prepare payload based on dataset type
    payload_data = _prepare_payload(ds_id, data)

    response = {
        "context": ctx,
        "message": {
            "contract": {
                "id": contract_id,
                "descriptor": {
                    "name": f"IES Data Exchange — {meta['name']}",
                    "shortDesc": meta["short_desc"],
                },
                "status": {"code": "ACTIVE"},
                "commitments": [{
                    "id": f"commitment-{ds_id}",
                    "status": {"descriptor": {"code": "CLOSED"}},
                    "resources": [{
                        "id": meta["id"],
                        "descriptor": {"name": meta["name"]},
                        "quantity": {"unitText": meta["record_count"], "unitCode": "EA", "value": "1"},
                    }],
                    "offer": {
                        "id": f"offer-{ds_id}-inline",
                        "descriptor": {"name": f"Inline Delivery — {meta['name']}"},
                        "resourceIds": [meta["id"]],
                    },
                }],
                "performance": [{
                    "id": f"perf-{ds_id}-delivery",
                    "status": {
                        "code": "DELIVERY_COMPLETE",
                        "name": f"{meta['name']} delivered inline",
                    },
                    "commitmentIds": [f"commitment-{ds_id}"],
                    "performanceAttributes": {
                        "@context": [DATASET_SCHEMA_URL, meta["ies_context"]],
                        "@type": "DatasetItem",
                        "schema:identifier": meta["id"],
                        "schema:name": meta["name"],
                        "schema:temporalCoverage": meta["temporal_coverage"],
                        "dataset:accessMethod": "INLINE",
                        "ies:schemaType": meta["ies_type"],
                        "ies:schemaContext": meta["ies_context"],
                        "dataPayload": payload_data,
                    },
                }],
                "participants": [_provider(ds_id), _extract_buyer(incoming)],
                "settlements": [{
                    "id": "settlement-bootcamp",
                    "considerationId": "consideration-bootcamp-free",
                    "status": "COMPLETE",
                    "settlementAttributes": {
                        "@context": PAYMENT_CONTEXT,
                        "@type": "Payment",
                        "beckn:paymentStatus": "COMPLETED",
                        "beckn:amount": {"currency": "INR", "value": 0},
                    },
                }],
            },
        },
    }

    await _send_response(response)
    return _ack()


# ---------------------------------------------------------------------------
# Payload preparation per dataset type
# ---------------------------------------------------------------------------

def _prepare_payload(ds_id: str, data) -> dict | list:
    """Prepare data for inline delivery — strip @context and sample if needed."""

    if ds_id == "telemetry":
        return _prepare_telemetry(data)
    elif ds_id == "arr-filings":
        return _prepare_arr(data)
    elif ds_id == "tariff-policy":
        return _prepare_tariff(data)
    else:
        return _strip_context(data)


def _prepare_telemetry(data: dict) -> dict:
    """Sample telemetry to keep payload size reasonable (~100KB instead of 3MB)."""
    sampled = _strip_context(data)
    if isinstance(sampled, dict) and "resources" in sampled:
        resources = sampled["resources"]
        if len(resources) > TELEMETRY_SAMPLE_RESOURCES:
            sampled["resources"] = resources[:TELEMETRY_SAMPLE_RESOURCES]
            sampled["reportName"] = (
                sampled.get("reportName", "Telemetry")
                + f" (sample: {TELEMETRY_SAMPLE_RESOURCES} of {len(resources)} resources)"
            )
    # Set proper @type for ONIX validation awareness
    sampled["@type"] = "IES_Report"
    sampled["objectType"] = "REPORT"
    return sampled


def _prepare_arr(data) -> dict | list:
    """Return full ARR filings (already reasonably sized at ~87KB)."""
    cleaned = _strip_context(data)
    # Ensure @type is set for each filing
    if isinstance(cleaned, list):
        for filing in cleaned:
            filing["@type"] = "ARR_FILING"
            filing["objectType"] = "ARR_FILING"
    return cleaned


def _prepare_tariff(data) -> dict:
    """Combine policies + programs into a single tariff intelligence payload."""
    policies = _strip_context(data)
    programs = _strip_context(datasets.get("programs", []))

    # Build a composite payload
    payload = {
        "@type": "IES_TariffIntelligence",
        "objectType": "TARIFF_INTELLIGENCE",
        "generatedAt": _now(),
        "description": "Machine-readable tariff policies with rate structures, energy slabs, and time-of-day surcharges",
        "programs": programs,
        "policies": policies,
    }
    return payload
