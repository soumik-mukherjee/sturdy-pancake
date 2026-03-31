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

1. **Regulatory & Policy processes** are fundamentally **document-oriented**, leading to version **ambiguity** and significant **difficulties in automation**. Tariff policies arrive as PDFs and are independently re-implemented across the sector, creating interpretation drift.
2. **Grid Observability is hindered** because **high-volume data** (telemetry, DER assets) cannot be easily shared with **Value Added Services (VAS)** to aid **observability and planning for grid optimization**. The **lack of data standards** prevents exchanging this data in a safe and reliable fashion.
3. **Measurement Integrity is missing**, specifically **authentic measurements** that cannot be disputed. Without cryptographically verifiable data, it is impossible to reliably establish the **divergence of actuals from plans**, undermining accountability.
4. **Customer data is lost in utilities**, trapped in institutional silos (CIS, MDMS, billing) with no portable, consent-governed mechanism to share it with consumers or authorized service providers.
5. **Research and planning data** is shared through ad-hoc bilateral arrangements with no standard discovery, access terms, or audit trails.

These are not five separate problems. They are one problem: the sector lacks a **unified data exchange specification** that differentiates public from private data, attaches trust proofs, and produces verifiable receipts — while keeping data at source.

---

## Energy Data Exchange in One Sentence

IES Energy Data Exchange defines a unified architecture for **public** (verifiable, open) and **private** (gated, consented) exchange — establishing the **data standards** and trust proofs required to transform fragmented telemetry into **trusted data** for **Value Added Services (VAS)**, grid optimization, and Policy as Code, all delivered through a single, repeatable specification.

---

## Architecture

The architecture defines core data structures and interaction patterns that can be used to build data exchange systems. It does not define a specific platform or service.  The common data structures allow for interoperability between different systems.  Data may be exchanged using differnt mechanisms such as verifiable credentials including data digests, tariff or other policy packages available over open directories, stream of realtime data exchange using open protocols like BECKN, MQTT or REST APIs + Webhooks.

The data exchange may happen over public directories or private inter party exchange.  Public directories allow for open data or catalogues to be posted by relevant authorities and consumed by anyone at any time without needing additional authorisation.  Private exchange requires participants to be authenticated and authorised to exchange data.  Public data could be used for data such as policy or triff definitions, open data, or data that is required to be shared publicly by regulation.  Private data exchange may be used for data such as consumer data, grid data, or data that is required to be shared privately by regulation.

```mermaid
graph BT
    %% Level 3: Outcomes
    subgraph Outcomes ["Trusted Outcomes"]
        direction LR
        VAS["Value Added Services (VAS)"]
        GO["Grid Optimization"]
        PaC["Policy as Code"]
    end

    %% Level 2: Exchange Channels
    subgraph Middle ["Exchange Mechanisms"]
        direction TB
        subgraph Public ["Public Exchange"]
            direction LR
            PT["Policy & Tariff Documents"]
        end
        subgraph Private ["Private Exchange"]
            direction LR
            VC["Verifiable Credentials"]
            RT["Real-time Streams"]
        end
    end

    %% Level 1: Foundation
    subgraph Bottom ["Common Data Structures"]
        direction LR
        DS["IES Common Envelope · JSON-LD · Data Digests"]
    end

    %% Flow: Foundation upwards
    Bottom --> Middle
    Middle --> Outcomes

    %% Styling
    classDef outcomes fill:#f6ffed,stroke:#52c41a,stroke-width:2px;
    classDef public fill:#e6f7ff,stroke:#1890ff,stroke-width:2px;
    classDef private fill:#fff7e6,stroke:#ffa940,stroke-width:2px;
    classDef structures fill:#f9f0ff,stroke:#722ed1,stroke-width:2px;

    class Outcomes,VAS,GO,PaC outcomes;
    class Public,PT public;
    class Private,VC,RT private;
    class Bottom,DS structures;
```

### Public Data Exchange

Public data is data containing no attributes with privacy or confidentiality implications — general-purpose datasets, regulatory aggregates, and data that is open by obligation or policy. It is discoverable by anyone, verifiable by anyone, hosted at source, and carries no access-gating or purpose-limiting controls. If a custodian requires access control or purpose constraints on a dataset, that dataset belongs in the private channel regardless of whether it contains consumer PII.

```mermaid
sequenceDiagram
    participant Accessor as Data Accessor
    participant DeDi as Directory / DeDi
    participant Custodian as Data Custodian

    Custodian->>DeDi: publish(document, public key)
    Accessor->>DeDi: lookup(entity) → document URL
    DeDi-->>Accessor: document URL + public key + attestation status
    Accessor->>Custodian: Access data
```

**What lives here:**
- Attested policy packs (executable tariff logic, test vectors, clause mappings)
- Public disclosure objects (derived from accepted regulatory filings, containing only permitted fields/aggregations)
- DER registry entries (public asset attributes, location, capacity)
- Participant directories (entity identity, endpoints, public keys, supported data types)
- Certified equipment lists, revocation registries, tariff schedules

**Upload mechanism:** Custodians upload their data to a self-maintained data store.  They register the data in DeDi with a URL pointing to the data store.  The DeDi entry includes the data's schema reference, hash, and license terms URL.  The DeDi entry is signed by the custodian establishing the root of trust.

**Access mechanism:** Access to the data is granted by the custodian to the data accessor based on the license terms URL.  The data accessor can then access the data from the custodian's data store.  In some scenarios, custodians may chose to make the directory entry public, but deploy access control on the data access.  Where the data is small, for example a tariff package, the data may be included in the directory entry itself.

**Discovery mechanism:** All public data is cacheable and accessible publicly.  To make the discovery of data easier - catalog files may be published by custodians in DeDi with URLs pointing to the catalog file.  This can be caches and indexed by any search and access mechanism such as web search or BECKN discovery.

**Trust model:** Content hashes over data objects, issuer digital signatures, public key lookup via directories. No central trust authority — verification is portable and deterministic.

**Data custodianship:** The entity with authority over the data hosts it and publishes its metadata to the directory. Policy publishers host policy packs. Regulators host public disclosure objects. DISCOMs host DER registry entries. Directory operators maintain the discovery index following IES directory specifications.

### Private Data Exchange

Private data is access-controlled, consent-gated.  Private data may contain sensitive consumer data or sensitive business data — though it need not. A custodian may route any dataset through the private channel if they require access control or usage terms, even when the data contains no PII.  The access mechanism may be BECKN, REST APIs + webhooks, credential pull via credential wallets, MQTT or other mechanisms.  BECKN and credential wallets are the recommended access mechanisms, though alternative methods may be used as per need.  IES data standards are highly recommended to enable interoperability.  Discovery of private data exchange may be assisted via public data exchange mechanisms.

```mermaid
sequenceDiagram
    participant Requester as Requester (e.g., Regulator)
    participant Provider as Provider (e.g., DISCOM)

    Requester->>Provider: /search {intent}
    Provider->>Requester: /on_search {matching items}

    Note over Requester,Provider: Credential presented at confirmation.
    Requester->>Provider: /confirm {filing/request + credential}
    Provider->>Requester: /on_confirm {payloadHash + payloadUrl + receipt}

    Provider->>Requester: /on_status {streaming data}
    Provider->>Requester: /on_status {streaming data} ...
    Provider->>Requester: /on_status {streaming data} ...
    Provider->>Requester: /on_status {streaming data} ...

```
Above diagram shows steraming data exchange over BECKN network.  Data exchange as a credential is as a credential pull into a wallet.  REST APIs with webhooks or MQTT may also be used for data exchange where necessary.

**What lives here:**
- Regulatory filings (DISCOM → regulator submissions with validation, attestation, receipts)
- Consumer-level data (meter data, billing, connection details — credential-issuance-first; API optional)
- Restricted disclosures (shared with authorised requesters under defined policy)
- Brokered datasets (research, planning — data stays at source, access terms codified, receipts generated)

**Transaction protocol:** BECKN transaction protocol, credential pull protocols like DigiLocker, REST APIs with webhooks or MQTT may also be used for data exchange where necessary.

**Access control:** Energy credentials (W3C Verifiable Credentials) gate every interaction. Institutional access is governed by role-based credentials with purpose constraints.

**Brokered exchange:** For data shared with third parties (researchers, policymakers, market analysts), IES follows DDM-aligned principles: data remains at source, contributor retains control, access terms are codified per accessor class, and every transaction produces a receipt.



### Data Standards

IES Data Exchange prioritizes interoperability by adopting and extending established international standards rather than defining bespoke formats. This ensures compatibility with global energy management systems and grid operational tools.

*   **OpenADR 3.0**: IES adopts or extends OpenADR 3.0 definitions for flexibility signals, demand-side management, and event-based communications where applicable.
*   **CIM Model**: For resource definitions, grid topology, and asset metadata, IES follows or extends the Common Information Model (IEC 61968/61970).

#### Data Classification

Data within the ecosystem is classified into three categories based on its frequency of change and delivery model:

1.  **Static Data**: Defined once or updated infrequently. This includes program registrations, resource definitions, participant metadata, and tariff policy frameworks.
2.  **Dynamic Data**: Information that changes frequently, typically exchanged as discrete events or continuous reports.
    *   **Events**: Time-bound signals, commands, or contracts. Examples include price signals, load limit commands for demand flexibility, and P2P contract commitments.
    *   **Reports**: Signals representing actual observed data, such as energy meter readings (actuals), voltages, and other telemetry.
3.  **Hybrid Data**: Data that combines relatively stable definitions with floating or periodically updated parameters (e.g., a resource with a fixed capacity but dynamic availability state).

#### Data Quality and Signal Attributes

To ensure trust and reliability, data objects may include additional attributes to signal:
*   **Data Quality**: Information regarding measurement accuracy, sensor health, or method of data acquisition (e.g., estimated vs. measured).
*   **Processing Requirements**: Specific flags or metadata required for regulatory compliance or automated processing.

#### Examples

##### Energy generation report including some ouutage

```json
{
  "objectType": "REPORT",
  "reportName": "Daily_Meter_with_DR_Impact",
  "eventID": "Afternoon_Peak_Shed",
  "clientName": "Resident_VEN_44",
  "resources": [
    {
      "resourceName": "SolarGeneration",
      "intervals": [
        { "id": 20, "intervalPeriod": { "start": "2026-03-24T10:00:00Z", "duration": "PT45M" }, 
          "payloads": [{ "type": "USAGE", "values": [0.0] }, { "type": "DATA_QUALITY", "values": ["MISSING"] }] },
        { "id": 28, "intervalPeriod": { "start": "2026-03-24T14:00:00Z", "duration": "PT30M" }, 
          "payloads": [{ "type": "USAGE", "values": [3.50] }] }
      ]
    },
    {
      "resourceName": "GridExport",
      "intervals": [
        { "id": 20, "intervalPeriod": { "start": "2026-03-24T10:00:00Z", "duration": "PT45M" }, 
          "payloads": [{ "type": "USAGE", "values": [0.0] }, { "type": "DATA_QUALITY", "values": ["MISSING"] }] },
        { "id": 28, "intervalPeriod": { "start": "2026-03-24T14:00:00Z", "duration": "PT30M" }, 
          "payloads": [{ "type": "USAGE", "values": [3.35] }] } 
      ]
    },
    {
      "resourceName": "GridImport",
      "intervals": [
        { "id": 20, "intervalPeriod": { "start": "2026-03-24T10:00:00Z", "duration": "PT45M" }, 
          "payloads": [{ "type": "USAGE", "values": [0.0] }, { "type": "DATA_QUALITY", "values": ["MISSING"] }] },
        { "id": 28, "intervalPeriod": { "start": "2026-03-24T14:00:00Z", "duration": "PT30M" }, 
          "payloads": [{ "type": "USAGE", "values": [0.0] }] }
      ]
    }
  ]
}
```

##### Self auditable energy report with a virtual aggregator and dyanmic pricing

```json
{
  "objectType": "REPORT",
  "reportName": "Aggregated_Audit_Telemetry",
  "eventID": "Peak_Price_Incentive_001",
  "clientName": "Virtual_Aggregator_01",
  "payloadDescriptors": [
    {
      "objectType": "REPORT_PAYLOAD_DESCRIPTOR",
      "payloadType": "USAGE",
      "readingType": "SUMMED",
      "units": "KWH"
    },
    {
      "objectType": "REPORT_PAYLOAD_DESCRIPTOR",
      "payloadType": "PRICE",
      "units": "KWH",
      "currency": "INR"
    }
  ],
  "resources": [
    {
      "resourceName": "AGGREGATED_REPORT",
      "intervals": [
        {
          "id": 28,
          "intervalPeriod": { "start": "2026-03-31T14:00:00Z", "duration": "PT1H" },
          "payloads": [
            { "type": "USAGE", "values": [22.50] },
            { "type": "PRICE", "values": [12.00] }
          ]
        }
      ]
    },
    {
      "resourceName": "METER_MASK_001",
      "intervals": [
        {
          "id": 28,
          "payloads": [
            { "type": "USAGE", "values": [1.10] },
            { "type": "PRICE", "values": [12.00] }
          ]
        }
      ]
    },
    {
      "resourceName": "METER_MASK_002",
      "intervals": [
        {
          "id": 28,
          "payloads": [
            { "type": "USAGE", "values": [0.65] },
            { "type": "PRICE", "values": [12.00] }
          ]
        }
      ]
    },
    {
      "resourceName": "METER_MASK_003",
      "intervals": [
        {
          "id": 28,
          "payloads": [
            { "type": "USAGE", "values": [0.90] },
            { "type": "PRICE", "values": [12.00] }
          ]
        }
      ]
    }
  ]
}
```
##### Example of telescopic tariff definition

```json
{
  "objectType": "PROGRAM",
  "programName": "Residential_Slab_Tariff",
  "attributes": [
    {
      "type": "TARIFF_STRUCTURE",
      "values": ["TELESCOPIC"]
    },
    {
      "type": "SLAB_DEFINITION",
      "values": [
        "0-100:4.50",
        "101-200:6.00",
        "201-plus:7.20"
      ]
    }
  ]
}
```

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

**Schema version coexistence:** The architecture MUST NOT assume synchronous schema upgrades across all participants. When IES publishes a new schema version, old and new versions will coexist across the ecosystem for an extended period. Implementers MUST NOT hard-code schema versions in their integrations. Requesters MUST dynamically interrogate the `@context` and `@type` fields in the incoming packet and validate against the declared schema. This is what makes the architecture extensible without requiring centrally coordinated cutover events.

---

## JSON-LD Base Context (IES Data Exchange Vocabulary)

```json
{
  "@context": {
    "ies": "ies-url/vocab#",
    "schema": "https://schema.org/",
    "xsd": "http://www.w3.org/2001/XMLSchema#",

    "id": "@did",
    "type": "@type",

    "issuer": { "@did": "ies:issuer", "@type": "@did" },
    "regulator": { "@did": "ies:regulator", "@type": "@did" },
    "requester": { "@did": "ies:requester", "@type": "@did" },
    "custodian": { "@did": "ies:custodian", "@type": "@did" },

    "period": "ies:period",
    "from": { "@did": "ies:from", "@type": "xsd:date" },
    "to": { "@did": "ies:to", "@type": "xsd:date" },
    "granularity": "ies:granularity",

    "filingType": "ies:filingType",
    "rulebook": { "@did": "ies:rulebook", "@type": "@did" },
    "rulebookVersion": "ies:rulebookVersion",
    "deadline": { "@did": "ies:deadline", "@type": "xsd:dateTime" },

    "integrity": "ies:integrity",
    "payloadHash": "ies:payloadHash",
    "payloadUrl": "ies:payloadUrl",
    "version": "ies:version",
    "supersedes": { "@did": "ies:supersedes", "@type": "@did" },

    "disclosureClass": "ies:disclosureClass",
    "derivedFrom": { "@did": "ies:derivedFrom", "@type": "@did" },

    "jurisdiction": "ies:jurisdiction",
    "consumerSegment": "ies:consumerSegment",
    "effectiveFrom": { "@did": "ies:effectiveFrom", "@type": "xsd:date" },
    "effectiveTo": { "@did": "ies:effectiveTo", "@type": "xsd:date" },

    "accessClass": "ies:accessClass",
    "consentRef": { "@did": "ies:consentRef", "@type": "@did" },
    "credentialRef": { "@did": "ies:credentialRef", "@type": "@did" },

    "payload": "ies:payload",
    "attachments": "ies:attachments"
  }
}
```

---

## Data Types (Payload Profiles)

IES Energy Data Exchange supports multiple payload profiles — each is a `message` body type within the common envelope.

### Profile Registry

| Profile | Channel | Purpose |
|---|---|---|
| `ies:Request` | Private | Regulator defines what dataset is required |
| `ies:Filing` | Private | DISCOM submits attested dataset against a request |
| `ies:ValidationReport` | Private | Deterministic validation result for a filing |
| `ies:Receipt` | Both | Acceptance/rejection proof binding content hash to parties |
| `ies:Disclosure` | Public | Public/restricted derived dataset from accepted filing |
| `ies:PolicyRecord` | Public | Registry metadata for policy discovery + version pointers |
| `ies:EffectivePolicyObject` | Public | Executable policy payload (tariff logic, test vectors) |
| `ies:DirectoryEntry` | Public | Entity/endpoint metadata for decentralised discovery |
| `ies:ConsentArtefact` | Private | Machine-readable, signed consent for data sharing |
| `ies:DataAccessAgreement` | Private | Codified access terms for brokered data exchange |

---

## Public Data Exchange — Specifications

### Directory Entry Schema

```json
{
  "@did": "string (URI/URN of entity)",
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
      "catalogUrl": "string (URL to the custodian's static dataset catalog)",
      "supportedDataTypes": ["ies:PolicyRecord", "ies:Disclosure", "..."],
      "supportedActions": ["on_search", "..."]
    }
  ],
  "publicKey": { "kid": "string", "kty": "string", "...": "JWK fields" },
  "attestation": {
    "attestedBy": "string (@did of attesting authority)",
    "attestedAt": "dateTime",
    "status": "active | suspended | revoked"
  }
}
```

### Policy as Code — Public Discovery Flow

Policy packs are published to the public data exchange as `ies:PolicyRecord` objects.

```mermaid
sequenceDiagram
    participant App as Policy Consumer App
    participant Dir as Directory / DeDi
    participant Reg as Policy Registry (e.g., SERC)

    App->>Dir: lookup(SERC Karnataka) → catalog URL
    Dir-->>App: catalog URL + public key + attestation status
    App->>Reg: GET /v1/catalog
    Reg-->>App: catalog (PolicyRecord entries + endpoints + hashes)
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

    Analyst->>Dir: lookup(SERC) → catalog URL
    Dir-->>Analyst: catalog URL + public key
    Analyst->>SERC: GET /v1/catalog
    SERC-->>Analyst: catalog (Disclosure entries + endpoints + hashes)
    Analyst->>SERC: GET /v1/disclosures/{disclosure_id}
    SERC-->>Analyst: Disclosure object (public payload + receipt link + hash verification)
```

### Discovery API (Public)

| Method | Path | Purpose |
|---|---|---|
| GET | `/.well-known/ies/data-exchange` | Endpoints, supported data types, DeDi registration pointer |
| GET | `/v1/catalog` | Fetch the custodian's dataset catalog (static JSON; may also be served as a plain file) |
| GET | `/v1/data/{record_id}` | Fetch a specific data object |
| GET | `/v1/policy-packs/{version_id}` | Fetch a specific policy pack version |
| GET | `/v1/disclosures/{disclosure_id}` | Fetch a specific disclosure |

---

## Private Data Exchange — Specifications

### Transaction Protocol

The private exchange uses the asynchronous request/callback pattern, generalised for all private data types.

| Action | Callback | Purpose |
|---|---|---|
| `search` | `on_search` | Discover available requests, filings, datasets (as permitted by credential) |
| `init` | `on_init` | Submit draft / pre-validate before commitment |
| `confirm` | `on_confirm` | Submit attested data object for acceptance; receive payloadHash + payloadUrl |
| `status` | `on_status` | Check processing / acceptance status; fetch receipt pointer or payloadUrl |
| `update` | `on_update` | Submit superseding version (correction, amendment) |
| `cancel` | `on_cancel` | Withdraw draft / invalidate in-flight submission |

Data does not travel through the protocol packet. The `on_confirm` or `on_status` callback carries a `payloadHash` (sha256 digest of the dataset, for integrity verification) and a `payloadUrl` (time-limited, dynamically generated, authorization-enforced URL from which the requester fetches the data directly from the custodian). See [Data transport](#private-data-exchange) above.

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
        Prov->>Req: POST /v1/on_confirm {payloadHash + payloadUrl + receipt}
    else Credential invalid
        Prov-->>Req: NACK {error: AUTH_CREDENTIAL_INVALID}
    end
```

### Regulatory Data Exchange — Private Filing Flow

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
    SERC->>DISCOM: POST /v1/on_confirm (Receipt: accepted/rejected + payloadHash)

    Note over SERC: If accepted, SERC may derive<br/>a Disclosure object → Public Exchange
```

### Brokered Data Exchange

For data shared with third parties (researchers, policymakers, market analysts), IES defines a `DataAccessAgreement` profile.

```json
{
  "@did": "string (URI/URN)",
  "@type": "ies:DataAccessAgreement",
  "dataProvider": "string (@did)",
  "dataAccessor": "string (@did)",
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
    { "party": "string (@did)", "kid": "string", "sig": "string" }
  ]
}
```

**Flow:** Accessor discovers data availability via public directory → requests access via private channel presenting credential + proposed terms → custodian evaluates and responds → upon agreement, accessor receives `payloadHash` + `payloadUrl` via receipt, fetches data directly from custodian endpoint.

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
| POST | `/v1/on_confirm` | Callback: acceptance receipt + payloadHash + payloadUrl |
| POST | `/v1/on_status` | Callback: status response + payloadUrl (if ready) |
| POST | `/v1/on_update` | Callback: update acknowledgment |
| POST | `/v1/on_cancel` | Callback: cancellation acknowledgment |

---

## Schemas

The following schemas explain the payload profiles within the private data exchange:

- **`ies:Request`** — Regulator defines what dataset is required, for what period, by when, under which rulebook.
- **`ies:Filing`** — DISCOM submits dataset payload (+ attachments) against a request, with integrity proof and version chain.
- **`ies:ValidationReport`** — Deterministic validation result for a filing under a specific rulebook.
- **`ies:Receipt`** — Regulator acknowledgment binding acceptance status to the filing's `payloadHash`. (Also used in public exchange for disclosure provenance.)
- **`ies:Disclosure`** — Public/restricted derived dataset linked to an accepted filing. Published to public exchange when disclosure class permits.
- **`ies:DatasetPayload`** — Observation-model payload with schema (dimensions + measures) and observations array.

The following schemas explain the payload profiles within the public data exchange:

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
        DeDi["Directories / DeDi<br/>(single registration + catalog pointer)"]
        PubAPI["Catalog + Public Retrieval APIs<br/>(GET endpoints, static files)"]
    end

    subgraph Private["Private Data Exchange"]
        PriAPI["Transaction APIs<br/>(async request/callback)"]
        CRED["Credential Verification"]
        CONSENT["Consent Engine + Off-channel Auth"]
        DURL["Authorized Data URL<br/>(payloadHash + payloadUrl)"]
    end

    subgraph Common["Common Layer"]
        ENV["IES Envelope"]
        JSONLD["JSON-LD Semantics"]
        RCPT["Receipt Generation"]
        CONF["Conformance Kit"]
    end

    SERC -->|publishes catalog| PubAPI
    SERC -->|hosts disclosures| PubAPI
    PP -->|publishes policy packs| PubAPI
    PP -->|registers catalog URL| DeDi
    DISCOM -->|files data| PriAPI
    DISCOM -->|registers DERs| DeDi
    DISCOM -->|issues consumer credentials| CO
    CO -->|presents credentials| CRED
    CO -->|grants consent| CONSENT

    PriAPI --> CRED
    PriAPI --> CONSENT
    PriAPI --> DURL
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
5. **Data transport conformance** — `payloadHash` present and verifiable; `payloadUrl` authorization-enforced at the download endpoint.
6. **Test vector conformance** (for policy packs) — deterministic execution producing identical outputs for the same pack version and inputs.

A conformance kit (validator + test vectors + reference payloads) will be published as part of the IES specification release.

---

## What Energy Data Exchange Does NOT Do

- Define DISCOM internal systems (CIS/MDMS/ERP/billing pipelines)
- Mandate centralised storage, ledger, or data repository
- Replace regulator portals, MIS systems, or vendor platforms
- Define regulatory policy intent (only the machine-verifiable representation)
- Operate as a data marketplace platform (IES defines the rails; implementations are federated)
- Require API endpoints for consumer personal data (credential issuance to consumer is the default; API is optional)

---

## Open Schema Principle

IES defines schemas for its anchor use cases (regulatory filings, meter data, policy packs, disclosures, consumer credentials). Beyond these, **the ecosystem may define and publish additional schemas** without requiring IES approval. Any schema used in an IES-based integration MUST be **openly published** — closed or proprietary schemas are not permitted for integrations that other parties depend on. Ecosystem-contributed schemas should be registered in the IES schema registry or an equivalent discoverable location so that implementers can discover and reuse them. IES does not act as a gatekeeper; it acts as a floor.


*India Energy Stack — Ministry of Power | REC Limited (Programme Nodal Agency) | FSR Global (Knowledge Partner)*
