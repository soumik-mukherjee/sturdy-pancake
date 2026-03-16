# UC2 — Regulatory Data Exchange
**Attested, Reusable Regulatory Filings (Create Once, Reuse Many)**  
**India Energy Stack (IES)**

---

## Overview

| Field | Value |
|---|---|
| **Use Case ID** | UC2 |
| **Use Case Name** | Regulatory Data Exchange |
| **Category** | Regulatory & Compliance |
| **Outcome Theme** | Trustworthy, reusable, machine-verifiable filings |
| **IES Role** | Standards, specs, reference profiles, conformance (not an operational platform) |

---

## Problem

Regulators require operational, commercial, and compliance datasets that are **comparable across utilities**, **defensible in proceedings**, and **available in time** to drive action. Today, reporting is largely document-first and re-created repeatedly:

1. **Redundant re-creation of the same data**  
   Similar datasets are assembled multiple times for different requesters (SERC/CERC, auditors, ministries, programs), increasing cost and inconsistency.

2. **Weak non-repudiation and version ambiguity**  
   "Which file was final?" leads to disputes, delays, reconciliation work, and reduced trust.

3. **Definition drift without machine-verifiable context**  
   Same metric name can imply different formulas, time windows, exclusions, or adjustments, without an attached, executable definition.

4. **Ad-hoc handling of confidentiality and public disclosure**  
   Some data must be private, some shareable under conditions, and some publishable—yet current mechanisms treat all outputs as similar "reports."

---

## Regulatory Data Exchange in One Sentence

UC2 defines **attested, versioned Filing Objects** (data + metadata + proofs) that can be **validated, signed, receipted, and reused** across many requesters—without re-creating the dataset each time.

---

## Core Concept: Filing Object as the Unit of Truth

A **Filing Object** is a machine-verifiable package representing a specific regulatory submission for a specific period.

It contains:
- **Filing content** — the dataset in a standard format
- **Semantic context** — what it represents, period, units, dimensions
- **Validation context** — which rulebook and version was applied
- **Issuer attestation** — authorized signatory proof
- **Integrity proof** — hash over the payload content
- **Receipt** — regulator acknowledgment, timestamped and signed

**Single Source of Truth (SoT) in UC2:**
> The **accepted Filing Object** (plus its receipt and version chain), not a centralized database.

Corrections happen via a **new version** that explicitly links (`supersedes`) to the prior version.

---

## Public vs Private Disclosure

UC2 treats disclosure class as a first-class property:

- **Private Filing** — accessible only to the regulator
- **Restricted Filing** — shareable with explicitly authorized requesters under defined policy
- **Public Disclosure** — a `ies:Disclosure` object derived from an accepted Filing, containing only permitted fields/aggregations, with a verifiable link back to the source filing and its receipt

UC2 does not prescribe who hosts public data; it specifies how disclosures are **derived and verified**.

---

## Exchange Pattern

All UC2 interactions follow an **asynchronous request / ACK / callback** pattern:

1. The initiating party sends a request message and receives an **immediate ACK** (transport-level confirmation of receipt).
2. The responding party processes the request and delivers the **business response** asynchronously via a callback.
3. Every request carries a `transaction_id` and `message_id` for correlation. The callback echoes the same `transaction_id`.

This pattern is transport-agnostic. The reference implementation uses HTTP POST endpoints. Message brokers or other async transports are equally valid—the requirement is the **message shape**, the correlation IDs, and the callback pairing.

### Standard Message Envelope

Every UC2 message uses this outer wrapper:

```json
{
  "ies_version": "x.x",
  "context": {  },
  "message": {  }
}
```

In slightly more detail for context:

```json
{
  "ies_version": "1.0",
  "context": {
    "domain":         "energy.regulatory",
    "action":         "<action-name>",
    "country":        "IND",
    "jurisdiction":   "<IES jurisdiction code, e.g. IN.MH>",
    "timestamp":      "<ISO 8601>",
    "transaction_id": "<globally unique>",
    "message_id":     "<unique per message>",
    "requester_id":   "<IES actor ID of initiating party>",
    "provider_id":    "<IES actor ID of responding party>",
    "ttl":            "<ISO 8601 duration, e.g. PT30S>"
  },
  "message": {
    "< one of the UC2 primitives below >"
  }
}
```

### Immediate ACK/NACK

Every inbound message MUST be acknowledged synchronously before processing begins:

```json
{
  "context": {
    "transaction_id": "<echoed>",
    "message_id":     "<echoed>"
  },
  "message": {
    "ack": { "status": "ACK" }
  }
}
```

On format or routing failure, replace `"ACK"` with `"NACK"` and include an `"error"` object:

```json
{
  "message": {
    "ack":   { "status": "NACK" },
    "error": { "code": "ERR_INVALID_SCHEMA", "message": "Missing required field: filingType" }
  }
}
```

### Actions

| Action | Callback | UC2 intent |
|---|---|---|
| `search` | `on_search` | Discover available filing requests, filing types, rulebook catalog, or prior accepted filings |
| `init` | `on_init` | Submit a draft filing for pre-validation (dry run, no receipt issued) |
| `confirm` | `on_confirm` | Submit an attested filing for acceptance and receipt issuance |
| `status` | `on_status` | Poll processing or acceptance status; fetch receipt pointer |
| `update` | `on_update` | Submit a corrected superseding version (links to prior via `supersedes`) |
| `cancel` | `on_cancel` | Withdraw a draft or in-flight submission (policy-dependent) |

---

## IES Vocabulary (`@context`)

UC2 uses a compact IES-native JSON-LD vocabulary hosted at `https://ies.gov.in/vocab/uc2/v1`. Implementations may reference it by URL or inline it. The vocabulary defines only what UC2 needs—it is not a general-purpose energy ontology.

```json
{
  "@context": {
    "ies":    "https://ies.gov.in/vocab#",
    "xsd":    "http://www.w3.org/2001/XMLSchema#",

    "issuer":         { "@id": "ies:issuer",         "@type": "@id" },
    "regulator":      { "@id": "ies:regulator",      "@type": "@id" },
    "requester":      { "@id": "ies:requester",      "@type": "@id" },

    "filingType":     "ies:filingType",
    "rulebook":       { "@id": "ies:rulebook",       "@type": "@id" },
    "rulebookVersion":"ies:rulebookVersion",
    "deadline":       { "@id": "ies:deadline",       "@type": "xsd:dateTime" },

    "period":         "ies:period",
    "from":           { "@id": "ies:from",           "@type": "xsd:date" },
    "to":             { "@id": "ies:to",             "@type": "xsd:date" },
    "granularity":    "ies:granularity",

    "version":        "ies:version",
    "supersedes":     { "@id": "ies:supersedes",     "@type": "@id" },
    "integrity":      "ies:integrity",
    "payloadHash":    "ies:payloadHash",

    "attestation":    "ies:attestation",
    "attestedBy":     { "@id": "ies:attestedBy",     "@type": "@id" },
    "signature":      "ies:signature",
    "keyRef":         { "@id": "ies:keyRef",         "@type": "@id" },

    "disclosureClass":"ies:disclosureClass",
    "derivedFrom":    { "@id": "ies:derivedFrom",    "@type": "@id" },
    "receipt":        { "@id": "ies:receipt",        "@type": "@id" },

    "payload":        "ies:payload",
    "attachments":    "ies:attachments"
  }
}
```

---

## Primitives

Each primitive is a JSON-LD typed object that appears inside `message` in the standard envelope. Schemas are shown first; examples follow each schema.

---

### 1. `ies:FilingRequest`

**Purpose:** the regulator defines what dataset is required, for which period, under which rulebook, and by when.

#### Schema

```json
{
  "@context":      "object | string (vocab URL)",
  "@id":           "string — stable URN, e.g. urn:ies:uc2:request:{id}",
  "@type":         "ies:FilingRequest",
  "requester":     "string — IES actor ID of the requesting authority",
  "filingType":    "string — controlled identifier for the filing type",
  "rulebook":      "string — URN of the rulebook governing this filing",
  "rulebookVersion":"string — semver",
  "period": {
    "from":        "date (ISO 8601)",
    "to":          "date (ISO 8601)",
    "granularity": "string — annual | quarterly | monthly | daily"
  },
  "deadline":      "dateTime (ISO 8601)",
  "payload": {
    "profile":             "string — IES dataset profile identifier",
    "requiredDimensions":  ["string"],
    "requiredMeasures":    ["string"]
  },
  "notes":         "string? — optional human-readable note"
}
```

#### Example

```json
{
  "@context":       "https://ies.gov.in/vocab/uc2/v1",
  "@id":            "urn:ies:uc2:request:REQ-2026-MH-PP-001",
  "@type":          "ies:FilingRequest",
  "requester":      "urn:ies:actor:SERC-MH",
  "filingType":     "power_purchase_summary",
  "rulebook":       "urn:ies:uc2:rulebook:RB-POWER-PURCHASE-v1",
  "rulebookVersion":"1.0.3",
  "period": {
    "from":         "2023-04-01",
    "to":           "2024-03-31",
    "granularity":  "annual"
  },
  "deadline":       "2026-03-15T18:30:00Z",
  "payload": {
    "profile":            "IES.UC2.ObservationModel.v0.1",
    "requiredDimensions": ["year", "seller", "plant", "fuel", "state"],
    "requiredMeasures":   ["energy_purchased_mu", "rate_per_unit_inr"]
  },
  "notes": "Include plant coordinates (lat/long) where available."
}
```

---

### 2. `ies:Filing`

**Purpose:** the issuer (DISCOM/utility) submits an attested dataset payload against a filing request. This object, once receipted, becomes the single source of truth.

#### Schema

```json
{
  "@context":      "object | string (vocab URL)",
  "@id":           "string — stable URN, e.g. urn:ies:uc2:filing:{id}",
  "@type":         "ies:Filing",
  "issuer":        "string — IES actor ID of the submitting party",
  "filingType":    "string — must match the FilingRequest",
  "period": {
    "from":        "date (ISO 8601)",
    "to":          "date (ISO 8601)",
    "granularity": "string"
  },
  "request":       "string — @id of the FilingRequest this responds to",
  "rulebook":      "string — URN of rulebook used",
  "rulebookVersion":"string — semver",
  "version":       "string — version of this filing (e.g. '1.0', '1.1')",
  "supersedes":    "string | null — @id of prior filing version if this is a correction",
  "integrity": {
    "algorithm":   "string — hash algorithm, e.g. 'sha256'",
    "payloadHash": "string — hex digest of the canonical payload"
  },
  "attestation": {
    "attestedBy":  "string — IES actor ID of the signing authority",
    "timestamp":   "dateTime (ISO 8601)",
    "algorithm":   "string — signature algorithm, e.g. 'Ed25519'",
    "signature":   "string — base64-encoded signature over payload hash",
    "keyRef":      "string — URL of the public key used for verification"
  },
  "payload":       "ies:DatasetPayload — see below",
  "attachments": [
    {
      "name":      "string",
      "mediaType": "string — MIME type",
      "hash":      "string — sha256:hex",
      "url":       "string? — optional retrieval URL"
    }
  ]
}
```

#### `ies:DatasetPayload` (inline)

The payload uses an **observation model**: a declared schema (dimensions + measures) and a list of observations, each of which is a combination of dimension values and measure values. This is compact, schema-verifiable, and compatible with tabular and columnar analysis tools.

```json
{
  "@type":   "ies:DatasetPayload",
  "profile": "string — IES dataset profile identifier",
  "dataset": {
    "datasetId": "string — stable identifier for this filing type",
    "title":     "string — human-readable"
  },
  "schema": {
    "dimensions": [
      {
        "key":        "string — column identifier",
        "valueType":  "string — string | number | date | date_year | geo_state | geo_district | enum | boolean",
        "enumValues": ["string"] 
      }
    ],
    "measures": [
      {
        "key":       "string — column identifier",
        "valueType": "string — number",
        "unit":      "string — MU | MW | MWh | INR | INR/kWh | %"
      }
    ]
  },
  "observations": [
    {
      "dims":     { "<dim_key>": "<value>", "...": "..." },
      "measures": { "<measure_key>": "<number>", "...": "..." }
    }
  ]
}
```

#### Example

```json
{
  "@context":       "https://ies.gov.in/vocab/uc2/v1",
  "@id":            "urn:ies:uc2:filing:FIL-2026-MH-PP-2023-24-001",
  "@type":          "ies:Filing",
  "issuer":         "urn:ies:actor:DISCOM-MSEDCL",
  "filingType":     "power_purchase_summary",
  "period": {
    "from":         "2023-04-01",
    "to":           "2024-03-31",
    "granularity":  "annual"
  },
  "request":        "urn:ies:uc2:request:REQ-2026-MH-PP-001",
  "rulebook":       "urn:ies:uc2:rulebook:RB-POWER-PURCHASE-v1",
  "rulebookVersion":"1.0.3",
  "version":        "1.0",
  "supersedes":     null,
  "integrity": {
    "algorithm":    "sha256",
    "payloadHash":  "sha256:3f4a9c8d..."
  },
  "attestation": {
    "attestedBy":   "urn:ies:actor:DISCOM-MSEDCL-CFO",
    "timestamp":    "2026-02-07T11:55:00Z",
    "algorithm":    "Ed25519",
    "signature":    "base64:AbCd1234...",
    "keyRef":       "https://msedcl.gov.in/.well-known/ies-keys/cfo.pub"
  },
  "payload": {
    "@type":   "ies:DatasetPayload",
    "profile": "IES.UC2.ObservationModel.v0.1",
    "dataset": {
      "datasetId": "power_purchase_summary",
      "title":     "Power Purchase by Source and Plant — FY 2023-24"
    },
    "schema": {
      "dimensions": [
        { "key": "year",   "valueType": "date_year" },
        { "key": "seller", "valueType": "string" },
        { "key": "state",  "valueType": "geo_state" },
        { "key": "plant",  "valueType": "string" },
        { "key": "fuel",   "valueType": "enum", "enumValues": ["Coal","Gas","Hydro","Solar","Wind","Nuclear","Other"] }
      ],
      "measures": [
        { "key": "energy_purchased_mu",  "valueType": "number", "unit": "MU" },
        { "key": "rate_per_unit_inr",    "valueType": "number", "unit": "INR/kWh" }
      ]
    },
    "observations": [
      {
        "dims":     { "year": 2023, "seller": "NTPC", "state": "Chhattisgarh", "plant": "KSTPS", "fuel": "Coal" },
        "measures": { "energy_purchased_mu": 1301.08, "rate_per_unit_inr": 3.42 }
      },
      {
        "dims":     { "year": 2023, "seller": "NHPC", "state": "Himachal Pradesh", "plant": "Chamera", "fuel": "Hydro" },
        "measures": { "energy_purchased_mu": 412.50, "rate_per_unit_inr": 2.18 }
      }
    ]
  },
  "attachments": [
    {
      "name":      "supporting_docs.pdf",
      "mediaType": "application/pdf",
      "hash":      "sha256:7b2e1f..."
    }
  ]
}
```

---

### 3. `ies:ValidationReport`

**Purpose:** the deterministic result of running a rulebook against a filing. Same filing + same rulebook = same result, always. This is what separates machine-verifiable compliance from document-first compliance.

#### Schema

```json
{
  "@context":       "object | string (vocab URL)",
  "@id":            "string — stable URN",
  "@type":          "ies:ValidationReport",
  "target":         "string — @id of the ies:Filing being validated",
  "rulebook":       "string — URN of rulebook used",
  "rulebookVersion":"string — semver",
  "validatedAt":    "dateTime (ISO 8601)",
  "result":         "string — pass | fail | pass_with_observations",
  "checks": [
    {
      "id":      "string — check identifier from the rulebook",
      "label":   "string — human-readable description",
      "status":  "string — pass | fail | warning",
      "message": "string? — detail on failure or warning"
    }
  ],
  "errors": [
    {
      "code":    "string — error code",
      "message": "string — human-readable",
      "path":    "string? — JSON path to the offending field"
    }
  ]
}
```

#### Example

```json
{
  "@context":       "https://ies.gov.in/vocab/uc2/v1",
  "@id":            "urn:ies:uc2:valrpt:VR-2026-MH-PP-001",
  "@type":          "ies:ValidationReport",
  "target":         "urn:ies:uc2:filing:FIL-2026-MH-PP-2023-24-001",
  "rulebook":       "urn:ies:uc2:rulebook:RB-POWER-PURCHASE-v1",
  "rulebookVersion":"1.0.3",
  "validatedAt":    "2026-02-07T12:05:00Z",
  "result":         "pass",
  "checks": [
    { "id": "CHK-001", "label": "All required dimensions present",          "status": "pass" },
    { "id": "CHK-002", "label": "All required measures present",            "status": "pass" },
    { "id": "CHK-003", "label": "Fuel enum values within declared set",     "status": "pass" },
    { "id": "CHK-004", "label": "Energy purchased > 0 for all records",     "status": "pass" },
    { "id": "CHK-005", "label": "Period matches FilingRequest",             "status": "pass" },
    { "id": "CHK-006", "label": "Issuer matches registered actor",         "status": "pass" }
  ],
  "errors": []
}
```

---

### 4. `ies:Receipt`

**Purpose:** the regulator's signed acknowledgment, binding an acceptance status to the filing's `payloadHash`. The receipt is the portable proof artifact—it travels to any future requester without re-submission.

#### Schema

```json
{
  "@context":    "object | string (vocab URL)",
  "@id":         "string — stable URN",
  "@type":       "ies:Receipt",
  "regulator":   "string — IES actor ID of the issuing authority",
  "issuedAt":    "dateTime (ISO 8601)",
  "target":      "string — @id of the ies:Filing being receipted",
  "payloadHash": "string — must match integrity.payloadHash in the Filing",
  "status":      "string — accepted | rejected | accepted_with_observations",
  "notes":       "string? — required when status is accepted_with_observations or rejected",
  "signatures": [
    {
      "signedBy":  "string — IES actor ID of the signer",
      "algorithm": "string — e.g. Ed25519",
      "value":     "string — base64-encoded signature",
      "keyRef":    "string — URL of the public key"
    }
  ]
}
```

#### Example

```json
{
  "@context":    "https://ies.gov.in/vocab/uc2/v1",
  "@id":         "urn:ies:uc2:receipt:RCT-2026-MH-PP-001",
  "@type":       "ies:Receipt",
  "regulator":   "urn:ies:actor:SERC-MH",
  "issuedAt":    "2026-02-07T12:10:00Z",
  "target":      "urn:ies:uc2:filing:FIL-2026-MH-PP-2023-24-001",
  "payloadHash": "sha256:3f4a9c8d...",
  "status":      "accepted",
  "notes":       null,
  "signatures": [
    {
      "signedBy":  "urn:ies:actor:SERC-MH-secretary",
      "algorithm": "Ed25519",
      "value":     "base64:XyZ789...",
      "keyRef":    "https://serc.mh.gov.in/.well-known/ies-keys/secretary.pub"
    }
  ]
}
```

---

### 5. `ies:Disclosure`

**Purpose:** a public or restricted extract derived from an accepted filing. Carries a cryptographic link back to the source receipt, so any consumer can verify the data without re-requesting the full filing.

#### Schema

```json
{
  "@context":       "object | string (vocab URL)",
  "@id":            "string — stable URN",
  "@type":          "ies:Disclosure",
  "derivedFrom":    "string — @id of the source ies:Filing",
  "receipt":        "string — @id of the accepted ies:Receipt",
  "disclosureClass":"string — public | restricted",
  "issuedAt":       "dateTime (ISO 8601)",
  "payloadHash":    "string — hash of this disclosure's payload (not the source filing's hash)",
  "payload":        "ies:DatasetPayload — permitted fields / aggregations only"
}
```

#### Example

```json
{
  "@context":       "https://ies.gov.in/vocab/uc2/v1",
  "@id":            "urn:ies:uc2:disclosure:DSC-2026-MH-PP-001",
  "@type":          "ies:Disclosure",
  "derivedFrom":    "urn:ies:uc2:filing:FIL-2026-MH-PP-2023-24-001",
  "receipt":        "urn:ies:uc2:receipt:RCT-2026-MH-PP-001",
  "disclosureClass":"public",
  "issuedAt":       "2026-02-08T09:00:00Z",
  "payloadHash":    "sha256:c4e1a2...",
  "payload": {
    "@type":   "ies:DatasetPayload",
    "profile": "IES.UC2.ObservationModel.v0.1",
    "dataset": {
      "datasetId": "power_purchase_summary",
      "title":     "Power Purchase by Fuel — FY 2023-24 (Aggregated, Public)"
    },
    "schema": {
      "dimensions": [
        { "key": "year",  "valueType": "date_year" },
        { "key": "state", "valueType": "geo_state" },
        { "key": "fuel",  "valueType": "enum" }
      ],
      "measures": [
        { "key": "energy_purchased_mu", "valueType": "number", "unit": "MU" }
      ]
    },
    "observations": [
      {
        "dims":     { "year": 2023, "state": "Maharashtra", "fuel": "Coal" },
        "measures": { "energy_purchased_mu": 42100.0 }
      }
    ]
  }
}
```

---

## End-to-End Interaction Example

The full flow from discovery to reuse:

### Step 1 — DISCOM discovers open requests (`search`)

```json
{
  "ies_version": "1.0",
  "context": {
    "domain":         "energy.regulatory",
    "action":         "search",
    "country":        "IND",
    "jurisdiction":   "IN.MH",
    "timestamp":      "2026-02-06T10:00:00Z",
    "transaction_id": "TXN-2026-02-06-0007",
    "message_id":     "MSG-2026-02-06-0007",
    "requester_id":   "urn:ies:actor:DISCOM-MSEDCL",
    "provider_id":    "urn:ies:actor:SERC-MH",
    "ttl":            "PT30S"
  },
  "message": {
    "intent": {
      "filingType": "power_purchase_summary",
      "period":     { "from": "2023-04-01", "to": "2024-03-31" }
    }
  }
}
```

**Immediate ACK:**

```json
{
  "context":  { "transaction_id": "TXN-2026-02-06-0007", "message_id": "MSG-2026-02-06-0007" },
  "message":  { "ack": { "status": "ACK" } }
}
```

**Callback (`on_search`):**

```json
{
  "ies_version": "1.0",
  "context": {
    "domain":         "energy.regulatory",
    "action":         "on_search",
    "country":        "IND",
    "jurisdiction":   "IN.MH",
    "timestamp":      "2026-02-06T10:00:02Z",
    "transaction_id": "TXN-2026-02-06-0007",
    "message_id":     "MSG-2026-02-06-0008",
    "requester_id":   "urn:ies:actor:DISCOM-MSEDCL",
    "provider_id":    "urn:ies:actor:SERC-MH"
  },
  "message": {
    "requests": [
      {
        "@context":       "https://ies.gov.in/vocab/uc2/v1",
        "@id":            "urn:ies:uc2:request:REQ-2026-MH-PP-001",
        "@type":          "ies:FilingRequest",
        "requester":      "urn:ies:actor:SERC-MH",
        "filingType":     "power_purchase_summary",
        "rulebook":       "urn:ies:uc2:rulebook:RB-POWER-PURCHASE-v1",
        "rulebookVersion":"1.0.3",
        "period":         { "from": "2023-04-01", "to": "2024-03-31", "granularity": "annual" },
        "deadline":       "2026-03-15T18:30:00Z"
      }
    ]
  }
}
```

### Step 2 — DISCOM submits attested filing (`confirm`)

The DISCOM tool packages the dataset, computes the `payloadHash`, gets it signed by the authorised signatory, and submits:

```json
{
  "ies_version": "1.0",
  "context": {
    "domain":         "energy.regulatory",
    "action":         "confirm",
    "country":        "IND",
    "jurisdiction":   "IN.MH",
    "timestamp":      "2026-02-07T12:00:00Z",
    "transaction_id": "TXN-2026-02-07-0001",
    "message_id":     "MSG-2026-02-07-0001",
    "requester_id":   "urn:ies:actor:DISCOM-MSEDCL",
    "provider_id":    "urn:ies:actor:SERC-MH",
    "ttl":            "PT30S"
  },
  "message": {
    "@context": "https://ies.gov.in/vocab/uc2/v1",
    "@id":      "urn:ies:uc2:filing:FIL-2026-MH-PP-2023-24-001",
    "@type":    "ies:Filing"
    "< ... full Filing object as shown in Primitives section ... >"
  }
}
```

**Immediate ACK** — transport accepted.

**Callback (`on_confirm`)** — regulator returns the `ies:Receipt`:

```json
{
  "ies_version": "1.0",
  "context": {
    "action":         "on_confirm",
    "transaction_id": "TXN-2026-02-07-0001",
    "message_id":     "MSG-2026-02-07-0009"
  },
  "message": {
    "@context":    "https://ies.gov.in/vocab/uc2/v1",
    "@id":         "urn:ies:uc2:receipt:RCT-2026-MH-PP-001",
    "@type":       "ies:Receipt",
    "regulator":   "urn:ies:actor:SERC-MH",
    "issuedAt":    "2026-02-07T12:10:00Z",
    "target":      "urn:ies:uc2:filing:FIL-2026-MH-PP-2023-24-001",
    "payloadHash": "sha256:3f4a9c8d...",
    "status":      "accepted",
    "signatures":  [{ "signedBy": "urn:ies:actor:SERC-MH-secretary", "algorithm": "Ed25519", "value": "base64:XyZ789..." }]
  }
}
```

### Step 3 — Future requester verifies without re-submission

A CAG auditor or another ministry can verify the filing independently:

1. Fetch the `ies:Receipt` by its `@id`
2. Recompute the hash of the FilingObject payload
3. Compare against `receipt.payloadHash`
4. Verify the signature on the receipt against the regulator's public key at `keyRef`

No contact with the DISCOM is needed. No re-submission. The receipt is self-contained proof.

---

## HTTP API Surface

The UC2 interaction pattern maps to HTTP endpoints as follows. These are **illustrative reference paths**; implementations may vary.

### Well-known discovery

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/.well-known/ies/uc2` | Returns endpoint URLs, supported filing types, and rulebook catalog pointers |

### Submission endpoints (initiating party → receiving party)

| Method | Path | Action |
|---|---|---|
| `POST` | `/uc2/v1/search`  | `search` |
| `POST` | `/uc2/v1/init`    | `init` |
| `POST` | `/uc2/v1/confirm` | `confirm` |
| `POST` | `/uc2/v1/status`  | `status` |
| `POST` | `/uc2/v1/update`  | `update` |
| `POST` | `/uc2/v1/cancel`  | `cancel` |

### Callback endpoints (receiving party → initiating party)

| Method | Path | Callback |
|---|---|---|
| `POST` | `/uc2/v1/on_search`  | `on_search` |
| `POST` | `/uc2/v1/on_init`    | `on_init` |
| `POST` | `/uc2/v1/on_confirm` | `on_confirm` |
| `POST` | `/uc2/v1/on_status`  | `on_status` |
| `POST` | `/uc2/v1/on_update`  | `on_update` |
| `POST` | `/uc2/v1/on_cancel`  | `on_cancel` |

Both sides expose both sets of endpoints. The initiating party's callback URL is declared in its IES actor registration.

---

## Pilot — Actors, Roles, Actions, and What to Build

This section describes who participates in the UC2 pilot, what each party does, what software modules they need, and what the IES sandbox provides.

### Pilot Scope

The pilot demonstrates one complete flow: a regulator requests a **Power Purchase Summary** filing from a DISCOM, the DISCOM submits an attested filing, the regulator issues a receipt, and a third party verifies the receipt without re-contacting either party.

One filing type. One DISCOM. One regulator. One end-to-end receipt. That is the success criterion.

---

### Actors, Roles, and Actions

The following table maps pilot participants to the IES taxonomy.

| IES Actor Type | Pilot Participant | Role | Actions performed |
|---|---|---|---|
| **Authority** | SERC (pilot state) | `FilingRequester` — publishes filing requests and validation rulebooks | `search` (publish catalog), `on_confirm` (receive filing, issue receipt) |
| **Authority** | SERC / designated publisher | `DisclosureIssuer` — derives and publishes public/restricted disclosures from accepted filings | Issues `ies:Disclosure` objects |
| **Network Utility** | DISCOM (pilot DISCOM) | `FilingIssuer` — assembles, attests, and submits filings | `search` (discover requests), `confirm` (submit filing), `status` (poll receipt) |
| **Technology Service Provider** | TSP (vendor) | `SystemImplementer` — builds the adapter layer for both DISCOM and/or Regulator | Implements all submission and callback endpoints; integrates with DISCOM internal systems |
| **Assurance** | CAG / internal audit (observer role in pilot) | `Verifier` — independently verifies receipts and version chains | Receipt verification API (read-only); no submission actions |

**No protocol binding** is mandated for UC2 beyond HTTP + JSON. There is no sector-specific wire protocol (no ICCP, no OpenADR, no IEEE 2030.5) because regulatory data exchange is an administrative workflow, not an operational grid protocol. The interaction pattern (async request / ACK / callback over HTTP) is sufficient.

---

### What Each Participant Needs to Build

#### DISCOM + TSP (DISCOM side)

| Module | Description |
|---|---|
| **Filing Packager** | Reads data from the DISCOM's internal system (CIS / ERP / Excel export). Maps it to the `ies:DatasetPayload` observation model (dimensions + measures). Produces a valid `ies:Filing` JSON. |
| **Hash + Attestation** | Computes `sha256` over the canonical payload JSON. Calls the signing key held by the authorised signatory (CFO / MD). Inserts `integrity` and `attestation` blocks into the Filing object. |
| **Submission Client** | POSTs the Filing to the regulator's `/uc2/v1/confirm` endpoint. Handles the immediate ACK. Waits for (or polls for) the `on_confirm` callback carrying the Receipt. |
| **Receipt Store** | Persists received Receipt objects, indexed by `target` (filing @id) and period. This is the DISCOM's audit-ready proof store. |
| **Callback Listener** | Exposes `/uc2/v1/on_confirm`, `/uc2/v1/on_status` endpoints to receive asynchronous responses from the regulator. |

#### Regulator + TSP (Regulator side)

| Module | Description |
|---|---|
| **Request Publisher** | Produces `ies:FilingRequest` objects and registers them in the IES sandbox catalog. Defines filing type, required dimensions/measures, rulebook reference, period, and deadline. |
| **Filing Receiver** | Exposes `/uc2/v1/confirm` endpoint. Receives inbound Filing objects. Validates envelope structure. Issues immediate ACK. Queues for validation. |
| **Validation Engine** | Runs the rulebook checks against the received `ies:Filing`. Produces an `ies:ValidationReport`. In the pilot, this is a simple rule checker with 5–8 deterministic checks (required fields, value ranges, period match, issuer match). |
| **Receipt Issuer** | After validation passes (or passes with observations), signs and issues the `ies:Receipt`. Posts the Receipt back to the DISCOM via the `on_confirm` callback. |
| **Disclosure Publisher** (optional in pilot) | Derives an `ies:Disclosure` from the accepted filing. Aggregates/redacts as required by policy. Publishes to the IES sandbox public catalog. |

#### IES Sandbox (provided by the programme team)

| Capability | What it provides |
|---|---|
| **Actor Registry** | Canonical IES actor IDs for all pilot participants. Public key directory for signature verification. |
| **Rulebook Catalog** | At least one published rulebook (`RB-POWER-PURCHASE-v1`) with 5–8 deterministic validation checks for the Power Purchase Summary filing type. |
| **Submission Relay** (optional) | A sandbox relay endpoint that routes Filing submissions between DISCOM and Regulator adapters during testing, so both parties don't need to be live simultaneously. |
| **Receipt Verification API** | `GET /uc2/v1/verify?receipt={@id}` — verifies a Receipt's signature and confirms the `payloadHash` matches the filed content. Used by auditors/verifiers without requiring DISCOM or Regulator involvement. |
| **Filing Request Catalog** | `GET /.well-known/ies/uc2` — lists open FilingRequests, supported filing types, and rulebook pointers. |
| **Test Vectors** | Sample FilingRequest + Filing + ValidationReport + Receipt for the Power Purchase Summary type. Used by TSPs to validate their adapter implementation before connecting to the sandbox. |

---

### Pilot Dependencies and Sequencing

```
Week 1
  ├── Programme team: publish Actor IDs in sandbox registry
  ├── Programme team: publish first rulebook (RB-POWER-PURCHASE-v1)
  ├── Regulator: publish FilingRequest to sandbox catalog
  └── DISCOM: identify data source; map to DatasetPayload schema

Week 2
  ├── TSP (DISCOM side): build Filing Packager + Hash/Attestation + Submission Client
  ├── TSP (Regulator side): build Filing Receiver + Validation Engine
  └── Both: test against sandbox test vectors

Week 3
  ├── End-to-end test: DISCOM submits → Regulator validates → Receipt issued → Third party verifies
  ├── Correction test: DISCOM resubmits with supersedes → new Receipt issued
  └── Gap list: open issues, ambiguities, governance decisions needed for Phase 2
```

**The pilot does not require:**
- Integration with DISCOM production systems (masked/sample data is fine)
- A production signing infrastructure (sandbox keys are acceptable for the pilot)
- A regulator portal (a simple adapter script is sufficient)
- Any centralized database or ledger

---

## Decentralization Position

UC2 does not require a centralized ledger or repository. A single source of truth is achieved via:

- issuer signatures (attestation)
- content hashes (integrity)
- version chaining (`supersedes`)
- receipts and timestamp proofs
- portable verification rules (rulebook + public keys)

Optional witness or timestamp services may be layered on top but are not mandated by UC2.

---

## Implementation Notes

- **IDs (`@id`)**: use URNs that are stable and globally unique. The recommended format is `urn:ies:uc2:{type}:{identifier}`. JSON-LD treats `@id` as a node identifier, enabling referencing without copying content.
- **Payload hashing**: compute the hash over the **canonical JSON** of the `payload` field only (not the full Filing object). Canonicalization should follow RFC 8785 (JSON Canonicalization Scheme) or an equivalent deterministic serialization agreed in the rulebook.
- **Versioning and corrections**: a corrected filing is a new `ies:Filing` object with an incremented `version` and a `supersedes` field pointing to the prior `@id`. The regulator issues a new Receipt against the corrected version. The version chain is the audit trail.
- **Attestation keys**: during the pilot, sandbox keys are acceptable. For production, keys must be held by a designated authorised signatory of the issuing organisation and resolvable at the `keyRef` URL.

---

## What UC2 Does NOT Do

- Define DISCOM internal data extraction pipelines (CIS / MDMS / ERP / Excel)
- Mandate centralized storage, ledger, or repository for filings
- Replace regulator portals or existing MIS systems
- Define regulatory policy intent (only the machine-verifiable representation of requirements and validation rules)
- Prescribe how a regulator's internal review or approval process works
