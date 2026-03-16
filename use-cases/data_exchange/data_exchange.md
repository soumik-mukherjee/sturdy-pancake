# IES Energy Data Exchange
**Unified Data Exchange Architecture and Specifications**
**India Energy Stack (IES)**

---

## Overview

| Field | Value |
|---|---|
| **Use Case Name** | Energy Data Exchange |
| **Category** | Data Exchange & Interoperability |
| **Outcome Theme** | Repeatable, verifiable, credential-gated data exchange across the energy ecosystem |
| **IES Role** | Specifications, schemas, credential profiles, interaction patterns, conformance (not an operational platform or data repository) |

---

## Problem

The Indian power sector generates vast quantities of data — regulatory filings, tariff policies, consumer records, DER asset information, market transactions, operational telemetry. Today this data moves through fragmented, bespoke channels:

1. **Regulatory filings** are document-first, re-created for each requester, with weak non-repudiation and version ambiguity.
2. **Tariff policies** arrive as PDFs and are independently re-implemented by each vendor and DISCOM, creating interpretation drift.
3. **Consumer data** is locked in institutional silos (CIS, MDMS, billing) with no portable, consent-governed sharing mechanism.
4. **Public disclosures** (open data about tariffs, DER registries, certified equipment) lack standardised discovery and verification.
5. **Research and planning data** is shared through ad-hoc bilateral arrangements with no standard access terms or audit trails.

These are not five separate problems. They are one problem: the sector lacks a **unified data exchange specification** that differentiates public from private data, attaches trust proofs, and produces verifiable receipts — while keeping data at source.

---

## Energy Data Exchange in One Sentence

IES Energy Data Exchange defines a unified architecture for **public** (discoverable, open, verifiable) and **private** (credential-gated, API-transacted, receipt-bound) data exchange across the power sector — using common envelopes, energy credentials, and interaction patterns that make Policy as Code, Regulatory Data Exchange, consumer data sharing, and brokered access all instances of the same specification.

---

## Architecture

```mermaid
graph TB
    subgraph EDX["IES Energy Data Exchange"]
        direction TB
        CL["Common Layer<br/>Envelope · Credentials · Receipts · JSON-LD"]

        subgraph PUB["Public Data Exchange"]
            direction LR
            DIR["Directories / DeDi"]
            PUBDATA["Policy Packs<br/>Public Disclosures<br/>DER Registries<br/>Participant Directories<br/>Tariff Schedules"]
            DIR --- PUBDATA
        end

        subgraph PRI["Private Data Exchange"]
            direction LR
            API["API-Based Transactions<br/>(async request/callback)"]
            PRIDATA["Regulatory Filings<br/>Consumer Data<br/>Restricted Disclosures<br/>Brokered Research Data"]
            API --- PRIDATA
        end

        CL --> PUB
        CL --> PRI
    end

    subgraph CRED["Energy Credentials"]
        direction LR
        IC["Issuer Verification<br/>(public)"]
        AC["Access Gating<br/>(private)"]
        CC["Consumer Consent<br/>(private)"]
    end

    EDX --> CRED
```

### Public Data Exchange

Public data is discoverable by anyone, verifiable by anyone, hosted at source.

```mermaid
sequenceDiagram
    participant Accessor as Data Accessor
    participant DeDi as Directory / DeDi
    participant Custodian as Data Custodian

    Accessor->>DeDi: search(filters: jurisdiction, type, date)
    DeDi-->>Accessor: catalog(matching records + endpoints + hashes)
    Accessor->>Custodian: GET /v1/data/{record_id}
    Custodian-->>Accessor: data object + signature + hash
    Note over Accessor: Verify signature against<br/>public key from directory
```

**What lives here:**
- Attested policy packs (executable tariff logic, test vectors, clause mappings)
- Public disclosure objects (derived from accepted regulatory filings, containing only permitted fields/aggregations)
- DER registry entries (public asset attributes, location, capacity)
- Participant directories (entity identity, endpoints, public keys, supported data types)
- Certified equipment lists, revocation registries, tariff schedules

**Discovery mechanism:** Custodians publish metadata records to decentralised directories. Directories expose standard search/query APIs. DeDi provides a cryptographically verifiable, on-chain layer for directory data — entity records, public keys, endpoints, attestation status. One search, multiple custodians.

**Trust model:** Content hashes over data objects, issuer digital signatures, public key lookup via directories. No central trust authority — verification is portable and deterministic.

**Data custodianship:** The entity with authority over the data hosts it and publishes its metadata to the directory. Policy publishers host policy packs. Regulators host public disclosure objects. DISCOMs host DER registry entries. Directory operators maintain the discovery index following IES directory specifications.

### Private Data Exchange

Private data is access-controlled, consent-gated, transacted via API-based protocols.

```mermaid
sequenceDiagram
    participant Requester as Requester (e.g., Regulator)
    participant Provider as Provider (e.g., DISCOM)

    Requester->>Provider: POST /v1/search {intent + credential}
    Provider-->>Requester: ACK
    Provider->>Requester: POST /v1/on_search {matching items}

    Requester->>Provider: POST /v1/confirm {filing/request + credential}
    Provider-->>Requester: ACK
    Provider->>Requester: POST /v1/on_confirm {receipt + status}

    Note over Requester,Provider: Credential presented at each step.<br/>Receipt binds content hash + parties + timestamp.
```

**What lives here:**
- Regulatory filings (DISCOM → regulator submissions with validation, attestation, receipts)
- Consumer-level data (meter data, billing, connection details — consent-gated)
- Restricted disclosures (shared with authorised requesters under defined policy)
- Brokered datasets (research, planning — data stays at source, access terms codified, receipts generated)

**Transaction protocol:** Asynchronous request/callback pattern. Standard packet envelope with context routing and correlation IDs. Immediate ACK/NACK for transport validation. Async business response via paired callback. Actions: `search/on_search`, `init/on_init`, `confirm/on_confirm`, `status/on_status`, `update/on_update`, `cancel/on_cancel`.

**Access control:** Energy credentials (W3C Verifiable Credentials) gate every interaction. If data belongs to or is about a consumer, the consumer's credential and consent artefact govern access. Institutional access is governed by role-based credentials with purpose constraints.

**Brokered exchange:** For data shared with third parties (researchers, policymakers, market analysts), IES follows DDM-aligned principles: data remains at source, contributor retains control, access terms are codified per accessor class, and every transaction produces a receipt.

### Common Layer

Both public and private exchange share:

| Component | Purpose |
|---|---|
| **IES Common Envelope** | Standard outer packet structure: `{ context, message }` with routing, correlation IDs, timestamps |
| **Energy Credentials** | Trust glue — issuer verification (public), access gating + consent (private) |
| **Receipts** | Verifiable proof binding parties, content hashes, timestamps, outcome status |
| **JSON-LD Semantics** | Data objects carry their own semantic context via `@context`; portable without shared databases |
| **Conformance Kit** | Validators + test vectors ensuring interoperable implementations |

---

## Common Envelope

All data exchange — public or private — uses a standard outer structure.

### Packet Schema

```json
{
  "context": {
    "domain": "string (e.g., 'energy.data', 'energy.regulatory', 'energy.policy')",
    "action": "string (e.g., 'search', 'confirm', 'on_search', 'on_confirm')",
    "country": "string (e.g., 'IND')",
    "timestamp": "dateTime (ISO 8601)",
    "transaction_id": "string (correlation across async pair)",
    "message_id": "string (unique per message)",
    "requester_id": "string (URI/URN of requesting party)",
    "requester_uri": "string (callback endpoint)",
    "provider_id": "string (URI/URN of providing party)",
    "provider_uri": "string (endpoint)",
    "ttl": "string (ISO 8601 duration)"
  },
  "message": {
    "@context": "object|array (JSON-LD context)",
    "@type": "string (IES data type)",
    "...": "payload per data type"
  }
}
```

### Immediate ACK/NACK

```json
{
  "context": { "transaction_id": "…", "message_id": "…" },
  "message": {
    "ack": { "status": "ACK | NACK" },
    "error": { "code": "string?", "message": "string?" }
  }
}
```

---

## JSON-LD Base Context (IES Data Exchange Vocabulary)

```json
{
  "@context": {
    "ies": "https://ies.gov.in/vocab#",
    "schema": "https://schema.org/",
    "xsd": "http://www.w3.org/2001/XMLSchema#",

    "id": "@id",
    "type": "@type",

    "issuer": { "@id": "ies:issuer", "@type": "@id" },
    "regulator": { "@id": "ies:regulator", "@type": "@id" },
    "requester": { "@id": "ies:requester", "@type": "@id" },
    "custodian": { "@id": "ies:custodian", "@type": "@id" },

    "period": "ies:period",
    "from": { "@id": "ies:from", "@type": "xsd:date" },
    "to": { "@id": "ies:to", "@type": "xsd:date" },
    "granularity": "ies:granularity",

    "filingType": "ies:filingType",
    "rulebook": { "@id": "ies:rulebook", "@type": "@id" },
    "rulebookVersion": "ies:rulebookVersion",
    "deadline": { "@id": "ies:deadline", "@type": "xsd:dateTime" },

    "integrity": "ies:integrity",
    "payloadHash": "ies:payloadHash",
    "version": "ies:version",
    "supersedes": { "@id": "ies:supersedes", "@type": "@id" },

    "disclosureClass": "ies:disclosureClass",
    "derivedFrom": { "@id": "ies:derivedFrom", "@type": "@id" },

    "jurisdiction": "ies:jurisdiction",
    "consumerSegment": "ies:consumerSegment",
    "effectiveFrom": { "@id": "ies:effectiveFrom", "@type": "xsd:date" },
    "effectiveTo": { "@id": "ies:effectiveTo", "@type": "xsd:date" },

    "accessClass": "ies:accessClass",
    "consentRef": { "@id": "ies:consentRef", "@type": "@id" },
    "credentialRef": { "@id": "ies:credentialRef", "@type": "@id" },

    "payload": "ies:payload",
    "attachments": "ies:attachments"
  }
}
```

---

## Data Types (Payload Profiles)

IES Energy Data Exchange supports multiple payload profiles — each is a `message` body type within the common envelope. The existing UC2 and UC3 schemas are preserved as profiles.

### Profile Registry

| Profile | Channel | Origin | Purpose |
|---|---|---|---|
| `ies:Request` | Private | UC2 | Regulator defines what dataset is required |
| `ies:Filing` | Private | UC2 | DISCOM submits attested dataset against a request |
| `ies:ValidationReport` | Private | UC2 | Deterministic validation result for a filing |
| `ies:Receipt` | Both | Common | Acceptance/rejection proof binding content hash to parties |
| `ies:Disclosure` | Public | UC2 | Public/restricted derived dataset from accepted filing |
| `ies:PolicyRecord` | Public | UC3 | Registry metadata for policy discovery + version pointers |
| `ies:EffectivePolicyObject` | Public | UC3 | Executable policy payload (tariff logic, test vectors) |
| `ies:DirectoryEntry` | Public | Common | Entity/endpoint metadata for decentralised discovery |
| `ies:ConsentArtefact` | Private | Common | Machine-readable, signed consent for data sharing |
| `ies:DataAccessAgreement` | Private | Common | Codified access terms for brokered data exchange |

---

## Public Data Exchange — Specifications

### Directory Entry Schema

```json
{
  "@id": "string (URI/URN of entity)",
  "@type": "ies:DirectoryEntry",
  "name": "string",
  "entityType": "string (DISCOM | SERC | CERC | GENCO | Aggregator | TSP | ...)",
  "jurisdiction": {
    "geography": { "geojson": "object (GeoJSON)" },
    "consumerSegment": "object?"
  },
  "endpoints": [
    {
      "protocol": "string (ies-edx-v1 | beckn-v1 | ...)",
      "uri": "string",
      "supportedDataTypes": ["ies:PolicyRecord", "ies:Disclosure", "..."],
      "supportedActions": ["search", "on_search", "..."]
    }
  ],
  "publicKey": { "kid": "string", "kty": "string", "...": "JWK fields" },
  "attestation": {
    "attestedBy": "string (@id of attesting authority)",
    "attestedAt": "dateTime",
    "status": "active | suspended | revoked"
  }
}
```

### Policy as Code — Public Discovery Flow

Policy packs are published to the public data exchange as `ies:PolicyRecord` objects. The schemas from UC3 are preserved in full (CommonHeader, JurisdictionFilter, GeoFilter, ConsumerSegmentFilter, PolicyRecord, EffectivePolicyObject, TariffPlan, ToDOverlay, DynamicPriceSignal).

```mermaid
sequenceDiagram
    participant App as Policy Consumer App
    participant Dir as Directory / DeDi
    participant Reg as Policy Registry (e.g., SERC)

    App->>Dir: search(kind=Tariff Order, jurisdiction=Karnataka, effective_on=2026-02-01)
    Dir-->>App: catalog(matching PolicyRecord entries + endpoints)
    App->>Reg: GET /v1/policy-packs/{policy_pack_version_id}
    Reg-->>App: EffectivePolicyObject (tariff logic + test vectors + attestation)
    Note over App: Verify signature, run test vectors,<br/>execute policy deterministically
```

### Disclosure — Public Access Flow

Disclosures are derived from accepted private filings and published to the public data exchange.

```mermaid
sequenceDiagram
    participant Analyst as Data Accessor
    participant Dir as Directory / DeDi
    participant SERC as Regulator (SERC)

    Analyst->>Dir: search(type=Disclosure, filing_type=power_purchase_summary, period=FY2025-26)
    Dir-->>Analyst: catalog(matching Disclosure entries + endpoints)
    Analyst->>SERC: GET /v1/disclosures/{disclosure_id}
    SERC-->>Analyst: Disclosure object (public payload + receipt link + hash verification)
```

### Discovery API (Public)

| Method | Path | Purpose |
|---|---|---|
| GET | `/.well-known/ies/data-exchange` | Endpoints, supported data types, directory pointers |
| POST | `/v1/search` | Discover data by filters (jurisdiction, type, date, segment) |
| GET | `/v1/data/{record_id}` | Fetch a specific data object |
| GET | `/v1/policy-packs/{version_id}` | Fetch a specific policy pack version |
| GET | `/v1/disclosures/{disclosure_id}` | Fetch a specific disclosure |

---

## Private Data Exchange — Specifications

### Transaction Protocol

The private exchange uses the asynchronous request/callback pattern from UC2, generalised for all private data types.

| Action | Callback | Purpose |
|---|---|---|
| `search` | `on_search` | Discover available requests, filings, datasets (as permitted by credential) |
| `init` | `on_init` | Submit draft / pre-validate before commitment |
| `confirm` | `on_confirm` | Submit attested data object for acceptance |
| `status` | `on_status` | Check processing / acceptance status; fetch receipt pointer |
| `update` | `on_update` | Submit superseding version (correction, amendment) |
| `cancel` | `on_cancel` | Withdraw draft / invalidate in-flight submission |

### Credential-Gated Access

Every private exchange request MUST include a credential reference. The provider validates the credential before processing.

```mermaid
sequenceDiagram
    participant Req as Requester
    participant Prov as Provider
    participant VR as Credential Verifier

    Req->>Prov: POST /v1/confirm {data + credentialRef}
    Prov->>VR: verify(credentialRef) → check signature, revocation, scope
    VR-->>Prov: valid | invalid
    alt Credential valid
        Prov-->>Req: ACK
        Prov->>Req: POST /v1/on_confirm {receipt}
    else Credential invalid
        Prov-->>Req: NACK {error: AUTH_CREDENTIAL_INVALID}
    end
```

**Consumer data access:** If the data being requested is about or belongs to a consumer, the request MUST include a `consentRef` pointing to a valid, unexpired `ies:ConsentArtefact`. The consent artefact specifies: what data, with whom, for what purpose, for how long, and revocation mechanism.

### Regulatory Data Exchange — Private Filing Flow

The UC2 schemas (Request, Filing, ValidationReport, Receipt) operate within the private exchange.

```mermaid
sequenceDiagram
    participant DISCOM
    participant SERC as Regulator (SERC)

    SERC->>DISCOM: POST /v1/search (active filing requests)
    DISCOM-->>SERC: ACK
    DISCOM->>SERC: POST /v1/on_search (list of open requests)

    DISCOM->>SERC: POST /v1/init (draft filing for pre-validation)
    SERC-->>DISCOM: ACK
    SERC->>DISCOM: POST /v1/on_init (ValidationReport)

    DISCOM->>SERC: POST /v1/confirm (attested filing)
    SERC-->>DISCOM: ACK
    SERC->>DISCOM: POST /v1/on_confirm (Receipt: accepted/rejected)

    Note over SERC: If accepted, SERC may derive<br/>a Disclosure object → Public Exchange
```

### Brokered Data Exchange

For data shared with third parties (researchers, policymakers, market analysts), IES defines a `DataAccessAgreement` profile.

```json
{
  "@id": "string (URI/URN)",
  "@type": "ies:DataAccessAgreement",
  "dataProvider": "string (@id)",
  "dataAccessor": "string (@id)",
  "accessorClass": "string (academic | government | commercial | civic)",
  "dataScope": {
    "dataTypes": ["string"],
    "jurisdiction": "JurisdictionFilter?",
    "period": { "from": "date", "to": "date" }
  },
  "terms": {
    "purpose": "string",
    "retention": "string (ISO 8601 duration)",
    "redistribution": "boolean",
    "pricing": { "model": "free | tiered | negotiated", "amount": "number?", "currency": "string?" }
  },
  "effectiveFrom": "date",
  "effectiveTo": "date",
  "integrity": { "agreementHash": "string (sha256:...)" },
  "signatures": [
    { "party": "string (@id)", "kid": "string", "sig": "string" }
  ]
}
```

**Flow:** Accessor discovers data availability via public directory → requests access via private channel presenting credential + proposed terms → custodian evaluates and responds → upon agreement, accessor receives data via API with receipt.

### Private API Surface

| Method | Path | Purpose |
|---|---|---|
| POST | `/v1/search` | Discover available data (filtered by credential scope) |
| POST | `/v1/init` | Pre-validate / draft submission |
| POST | `/v1/confirm` | Submit attested data for acceptance |
| POST | `/v1/status` | Check status / fetch receipt |
| POST | `/v1/update` | Submit superseding version |
| POST | `/v1/cancel` | Withdraw / invalidate |
| POST | `/v1/on_search` | Callback: search results |
| POST | `/v1/on_init` | Callback: pre-validation result |
| POST | `/v1/on_confirm` | Callback: acceptance receipt |
| POST | `/v1/on_status` | Callback: status response |
| POST | `/v1/on_update` | Callback: update acknowledgment |
| POST | `/v1/on_cancel` | Callback: cancellation acknowledgment |

---

## Preserved Schemas

### From UC2 (Regulatory Data Exchange)

The following schemas are preserved in full as payload profiles within the private data exchange:

- **`ies:Request`** — Regulator defines what dataset is required, for what period, by when, under which rulebook.
- **`ies:Filing`** — DISCOM submits dataset payload (+ attachments) against a request, with integrity proof and version chain.
- **`ies:ValidationReport`** — Deterministic validation result for a filing under a specific rulebook.
- **`ies:Receipt`** — Regulator acknowledgment binding acceptance status to the filing's `payloadHash`. (Also used in public exchange for disclosure provenance.)
- **`ies:Disclosure`** — Public/restricted derived dataset linked to an accepted filing. Published to public exchange when disclosure class permits.
- **`ies:DatasetPayload`** — Observation-model payload with schema (dimensions + measures) and observations array.

### From UC3 (Energy Policy as Code)

The following schemas are preserved in full as payload profiles within the public data exchange:

- **`ies:PolicyRecord`** — Registry metadata with CommonHeader (including JurisdictionFilter with GeoJSON + ConsumerSegmentFilter) and pointers to effective versions.
- **`ies:EffectivePolicyObject`** — Executable policy payload with pricing model, clause mapping, and test vectors.
- **`ies:TariffPlan`** — Fixed/demand/energy components with slab-based or flat pricing.
- **`ies:ToDOverlay`** — Time-of-day slot adjustments.
- **`ies:DynamicPriceSignal`** — Time-series pricing (day-ahead, real-time, event-based).
- **`ies:CommonHeader`** — Shared header with policy name, issuing authority, jurisdiction, instrument reference, effective dates, status, attestation fields.

---

## End-to-End Architecture

```mermaid
graph TB
    subgraph Custodians["Data Custodians (data stays here)"]
        SERC["SERC / CERC"]
        DISCOM["DISCOMs"]
        PP["Policy Publishers"]
        CO["Consumers (wallets)"]
    end

    subgraph Public["Public Data Exchange"]
        DeDi["Directories / DeDi<br/>(discovery + verification)"]
        PubAPI["Public Retrieval APIs<br/>(GET endpoints)"]
    end

    subgraph Private["Private Data Exchange"]
        PriAPI["Transaction APIs<br/>(async request/callback)"]
        CRED["Credential Verification"]
        CONSENT["Consent Engine"]
    end

    subgraph Common["Common Layer"]
        ENV["IES Envelope"]
        JSONLD["JSON-LD Semantics"]
        RCPT["Receipt Generation"]
        CONF["Conformance Kit"]
    end

    SERC -->|publishes metadata| DeDi
    SERC -->|hosts disclosures| PubAPI
    PP -->|publishes policy packs| PubAPI
    PP -->|publishes metadata| DeDi
    DISCOM -->|files data| PriAPI
    DISCOM -->|registers DERs| DeDi
    CO -->|presents credentials| CRED
    CO -->|grants consent| CONSENT

    PriAPI --> CRED
    PriAPI --> CONSENT
    PriAPI --> RCPT
    PubAPI --> RCPT

    Common --> Public
    Common --> Private
```

---

## Conformance

Implementations MUST pass:

1. **Envelope conformance** — correct packet structure, correlation ID handling, ACK/NACK semantics.
2. **Schema conformance** — valid JSON-LD objects for each payload profile.
3. **Credential conformance** — correct credential presentation, signature verification, revocation checking.
4. **Receipt conformance** — receipt generation with correct content hashes and timestamp binding.
5. **Test vector conformance** (for policy packs) — deterministic execution producing identical outputs for the same pack version and inputs.

A conformance kit (validator + test vectors + reference payloads) will be published as part of the IES specification release.

---

## What Energy Data Exchange Does NOT Do

- Define DISCOM internal systems (CIS/MDMS/ERP/billing pipelines)
- Mandate centralised storage, ledger, or data repository
- Replace regulator portals, MIS systems, or vendor platforms
- Define regulatory policy intent (only the machine-verifiable representation)
- Operate as a data marketplace platform (IES defines the rails; implementations are federated)

---

## Relationship to DDM

The Decentralised Data Marketplace (DDM) thesis from NFH/Beckn informs the brokered exchange philosophy within private data exchange. Key inherited principles:

- **Data remains at origin** — custodians host; no central aggregation.
- **Contributor control** — custodians set access terms per accessor class.
- **Market mechanisms** — differential pricing and licensing for commercial, academic, government access.
- **Decentralised discovery** — DeDi and directory infrastructure for public data.
- **Receipts and provenance** — every transaction produces verifiable evidence.

IES applies these principles to the energy sector context with sector-specific schemas, credential models, and conformance requirements. IES is not dependent on any single protocol for implementation; the specification defines the packet shape, semantic model, and interaction pattern — transport can be HTTP, message brokers, or other mechanisms.

---

*India Energy Stack — Ministry of Power | REC Limited (Programme Nodal Agency) | FSR Global (Knowledge Partner)*
