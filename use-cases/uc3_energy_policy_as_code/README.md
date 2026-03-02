# UC3 — Energy Policy as Code
**Machine-Readable Policy Packs and Deterministic Execution**  
**India Energy Stack (IES)**

---

## General Use Case Discussion

### Overview (from earlier draft)

| Field | Value |
|---|---|
| **Use Case ID** | UC3 |
| **Use Case Name** | Energy Policy as Code |
| **Category** | Policy & Governance |
| **Outcome Theme** | Uniform implementation, faster change propagation, audit-ready traces |
| **IES Role** | Standards/specs + trust anchors + conformance (not a policy portal or execution platform) |

### Problem

Policies (tariffs, subsidies, rebates, surcharges, eligibility rules, program rules) are issued as documents and then translated into system logic across DISCOMs and vendors. This translation introduces:

1. **Implementation drift**  
   Same policy intent yields different outcomes across DISCOMs/vendors due to bespoke interpretations.

2. **Slow propagation of amendments**  
   Changes take weeks/months to reach every billing/program platform consistently.

3. **Version ambiguity**  
   Disputes arise around “what was in force, when, and for whom,” especially during audits and hearings.

4. **Weak decision explainability**  
   It is hard to prove why a consumer or category received a specific charge/benefit, beyond opaque system logic.

### UC3 in One Sentence

UC3 standardizes policies as **versioned, machine-readable Policy Packs** that can be **validated, attested, discovered, executed deterministically, and audited** consistently across participants.

### Core Concept: Policy Pack as the Unit of Truth

A **Policy Pack** is a verifiable artifact that represents a policy (or computable subset) with:
- **Scope** (jurisdiction, categories, applicability)
- **Definitions** (units, windows, variables)
- **Rules** (eligibility + computations + overrides)
- **Effective dates and versioning**
- **Clause mapping** (references to source instrument)
- **Test vectors** (inputs → expected outputs for conformance)
- **Attestation** (authorized sign-off proof)

**Single Source of Truth (SoT)** in UC3 is the **attested Policy Pack version**, not a centralized policy portal.

### Create Once, Reuse Many (Policy Reusability)

Once a Policy Pack version is published and attested:
- DISCOMs and vendors should **consume the same pack**,
- run the same conformance tests,
- produce consistent outputs,
- and attach policy-version references in decision traces and receipts.

This eliminates repeated “manual translation” of the same tariff/order into multiple systems.

### Trust Anchors (IES-specified)

UC3 depends on explicit trust anchors (IES defines the profiles/interfaces; implementations can vary):

1. **Directory / Key Registry**  
   Identifiers, public keys, endpoints, supported pack types, supported versions.

2. **Policy Pack Profiles**  
   Required fields for pack envelope, versioning, effective dates, clause references, attestation fields.

3. **Policy-as-Code Rule Format + Execution Semantics**  
   Deterministic evaluation rules and standard outputs/traces.

4. **Conformance Kit**  
   Validator + test vectors to ensure two implementers produce identical outputs for the same pack version.

5. **Audit Receipt / Trace Profile**  
   Standard “why” artifact: policy_version_id + permitted inputs + outputs + triggered clauses + timestamps + hashes.

### Applicability of IES

IES applies because policy execution spans many organizations and platforms, where document-led, bespoke implementations do not scale.

**IES contribution:**
- Publish and discover **versioned Policy Packs**
- Validate packs via **standard validators + rulebooks**
- Ensure consistent behavior via **test vectors + conformance**
- Enable defensible outcomes via **receipts and traces**
- Support amendment/change control via **versioning + effective-date transitions**

### Before IES vs After IES (Where IES Adds Value)

| Dimension | Before IES (Typical today) | After IES (UC3) |
|---|---|---|
| **Policy representation** | Text orders/circulars interpreted manually | **Policy Packs**: machine-readable, versioned, clause-linked artifacts |
| **Implementation consistency** | Vendor/DISCOM-specific logic → drift | Deterministic execution semantics + conformance tests reduce drift |
| **Change propagation** | Amendments roll out slowly and unevenly | Versioned packs with effective dates enable faster, uniform rollout |
| **Single source of truth** | Multiple “translated” implementations exist | SoT = **attested Policy Pack version** referenced everywhere |
| **Validation gate** | Reviews are manual; errors ship into production | Standard validators + **test vectors** as a formal validation gate |
| **Explainability (“why this outcome?”)** | Opaque system logic; poor traceability | Standard **trace/receipt** referencing policy version + triggered clauses |
| **Audit readiness** | Hard to reproduce decisions from past periods | Reproducible execution tied to a specific version and inputs |
| **Interoperability** | Each policy needs bespoke integration | Common pack/profile interfaces reduce bespoke work across ecosystem |
| **Governance & sign-off** | PDFs signed; logic changes not provably tied | **Attestation over pack hash** ties sign-off to executable content |
| **IES role clarity** | Not applicable | IES defines **formats, semantics, conformance** (not portals/workflows) |

**Outside IES scope:**
- Legal drafting and adjudication
- Internal DISCOM approvals/governance workflows
- Vendor release management and UI portals
- Payment/settlement integrations beyond computed outputs and traces

### Stakeholders

| Stakeholder | Role | What they get |
|---|---|---|
| **Policy Owner / Regulator (SERC/CERC, Govt)** | Defines and publishes packs | Faster rollout, fewer disputes, audit-ready evidence |
| **DISCOMs** | Consume packs; execute rules | Uniform decisions, quicker amendments, explainability |
| **Technology Providers / Vendors** | Implement and integrate | Standard artifacts, less bespoke work, conformance clarity |
| **Consumers / Participants** | Receive decisions | Predictable outcomes and reasons |
| **Auditors / Programs / Ministries** | Verify outcomes | Reproducible rule execution linked to versioned packs |

### Key Outcomes

- **Primary:** Uniform, deterministic implementation of tariff/policy logic across ecosystems
- **Secondary:** Faster change propagation with clear effective dates and version transitions
- **Tertiary:** Strong auditability via verifiable receipts/traces tied to pack versions

### Architecture Diagrams

#### Actors and Connections
![UC3 Actors Diagram](../../implementation-guides/03_energy_policy_as_code/images/uc3-actors-new.mmd-2026-02-01-014519.svg)

---

## Actors

- **Regulator / SERC**: issues tariff orders, defines applicability, and publishes official sources
- **DISCOM / Utility**: applies policy for billing and settlements; may publish utility-level overlays/signals
- **Market / Platform Provider**: consumes executable policies to compute charges and settle outcomes
- **Consumer / Prosumer**: sees explainable tariff computation and price signals
- **Auditor / Govt**: verifies that applied tariff matches policy pack

---

## Primitives & Data Model (v0.2)

UC3 standardizes a **single self-contained artifact**: the **Policy Pack**.  
Earlier UC3 drafts described `PolicyRecord` + `EffectivePolicyObject (EPO)` and a heavy `JurisdictionFilter`. Those are now **deprecated** in favor of a simpler, verifiable **PolicyPack** file with a stable envelope and a pluggable payload.

### PolicyPack (unit of truth)

A Policy Pack is a versioned, portable file that can be:
- **read** (envelope metadata),
- **matched** to a context (structured jurisdiction filter),
- **executed deterministically** (payload + declared inputs/outputs),
- **conformance-tested** (mandatory test vectors),
- **audited** (clause map + execution trace),
- **trusted** (attestation over pack hash).

#### Skeleton (conceptual)
```
PolicyPack
├── envelope          ← IES-defined, universal, mandatory
│   ├── identity      ← what is this pack?
│   ├── provenance    ← who created/attested it?
│   ├── jurisdiction  ← where / to whom does it apply?
│   ├── lifecycle     ← when is it effective? what does it replace?
│   └── source        ← which human-readable instrument is it derived from?
│
├── payload           ← pluggable, varies by policy type/profile
│   ├── profile       ← which IES profile does this follow? (or "custom")
│   ├── inputs        ← declared: what does an executor need?
│   ├── rules         ← computable logic (profile-specific structure)
│   └── outputs       ← declared: what does the executor produce?
│
├── test_vectors      ← mandatory (inputs → expected outputs)
├── clause_map        ← optional but recommended (link back to legal text)
└── attestation       ← mandatory for production packs (signature over pack hash)
```

#### Top-level structure (minimum)
```json
{
  "ies_policy_pack": "1.0",
  "envelope": { "...": "..." },
  "payload": { "...": "..." },
  "test_vectors": [ { "...": "..." } ]
}
```

---

### Layer 1: Envelope (IES-defined, universal)

The envelope is readable by any system **without** understanding the payload. It is stable across all policy types.

#### Envelope fields (high level)
- `identity`: `pack_id`, `version`, `name`, `pack_type`
- `provenance`: `author` (who encoded), `issuing_authority` (who issued the order)
- `jurisdiction`: structured applicability filter (see below)
- `lifecycle`: `effective_from`, `effective_to`, `status`, `supersedes`, `transition_note`
- `source`: `instrument_type`, `instrument_reference`, `source_url`, `issuance_date`

---

### Jurisdiction (structured applicability filter)

`jurisdiction` is **not** a flat string + free-form bag. It is a structured object with composable dimensions:

- **Geography**: `jurisdiction_code` + `jurisdiction_type` (+ optional `jurisdiction_label`)
- **Entities** (optional but recommended): typed list such as DISCOM/TRANSCO/Regulator/etc.
- **Network context** (optional): voltage levels, segment, feeder ids, optional GeoJSON boundary
- **Applicability tags** (optional): domain-specific key-value filters (escape hatch)

A pack matches a context **iff every populated dimension matches**; unpopulated dimensions mean “applies to all”.

#### Jurisdiction schema (shape)
```json
{
  "jurisdiction_code": "IN.KA",
  "jurisdiction_label": "Karnataka",
  "jurisdiction_type": "state",
  "entities": [
    { "entity_code": "BESCOM", "entity_type": "utility", "entity_label": "..." }
  ],
  "network_context": {
    "voltage_levels": ["LT"],
    "network_segment": "distribution",
    "feeder_ids": ["..."],
    "geo_boundary": { "type": "Polygon", "coordinates": [ ... ] }
  },
  "applicability_tags": {
    "category": "LT_domestic",
    "supply_type": "single_phase"
  }
}
```

---

### Layer 2: Payload (pluggable, profile-driven)

IES defines the **contract**, not a universal rule language.

#### Payload contract (always present)
```json
{
  "profile": { "profile_id": "ies:tariff:v1|...|custom", "profile_version": "..." },
  "inputs":  { "declared_inputs": [ { "name": "...", "type": "...", "unit": "...", "required": true } ] },
  "rules":   { "description": "profile-specific structure" },
  "outputs": { "declared_outputs": [ { "name": "...", "type": "...", "unit": "..." } ] }
}
```

If no published profile fits, authors can use `profile_id: "custom"` with any JSON structure **but must still** declare inputs/outputs and provide test vectors.

---

### Layer 2a: Tariff Profile (`ies:tariff:v1`)

The first IES-published payload profile is **tariff**. It composes tariffs from component types rather than forcing one universal tariff table.

#### Tariff `rules` (shape)
```json
{
  "components": [
    {
      "component_id": "fixed_charge",
      "type": "fixed",
      "basis": "per_month",
      "amount_inr": 120,
      "clause_ref": "..."
    },
    {
      "component_id": "energy_charge",
      "type": "slabbed",
      "input_variable": "consumption_kwh",
      "unit": "INR/kWh",
      "slab_mode": "incremental|telescopic",
      "slabs": [
        { "from": 0, "to": 100, "rate": 4.50 },
        { "from": 101, "to": 200, "rate": 6.00 },
        { "from": 201, "to": null, "rate": 7.20 }
      ],
      "clause_ref": "..."
    }
  ],
  "overlays": [
    {
      "overlay_id": "tod_evening_peak",
      "type": "tod",
      "applies_to": "energy_charge",
      "time_zone": "Asia/Kolkata",
      "slots": [ { "name": "peak_evening", "from": "18:00", "to": "22:00" } ],
      "adjustments": [ { "slot": "peak_evening", "mode": "multiplier", "value": 1.10 } ],
      "conditions": { "requires_metering": ["smart", "tod"] },
      "clause_ref": "..."
    }
  ],
  "surcharges": [
    {
      "surcharge_id": "electricity_duty",
      "type": "percentage",
      "applies_to": ["energy_charge"],
      "value": 0.05,
      "label": "Electricity Duty @ 5%",
      "clause_ref": "..."
    }
  ]
}
```

---

### Layer 3: Test vectors (mandatory)

A pack without test vectors is just a data file. Test vectors define conformance and remove ambiguity around slab boundaries, rounding, surcharge order, etc.

```json
{
  "test_vectors": [
    {
      "label": "LT domestic — 150 kWh, no ToD",
      "inputs": { "consumption_kwh": 150 },
      "expected_outputs": { "total_charge_inr": 925.50 }
    }
  ]
}
```

---

### Layer 4: Clause map (optional but recommended)

Links computable parts back to specific clauses/pages/rows in the source instrument for audit/dispute resolution.

```json
{
  "clause_map": [
    { "clause_ref": "TARIFF-LT-DOM-ENERGY-01", "label": "Energy charge slabs", "source": "..." }
  ]
}
```

---

### Attestation (mandatory for production packs)

Attestation is the trust mechanism: signature over the pack hash by an authorized party.

```json
{
  "attestation": {
    "attested_by": { "name": "...", "actor_id": "...", "role": "Pack Attestor" },
    "timestamp": "2025-04-02T10:00:00+05:30",
    "pack_hash": { "algorithm": "sha256", "value": "..." },
    "signature": { "algorithm": "Ed25519", "value": "...", "public_key_ref": "..." }
  }
}
```

---

### Execution trace / receipt (runtime output, not part of the pack)

Implementations SHOULD emit a trace for every deterministic evaluation to support auditability and reproducibility.

At minimum, a trace includes:
- `pack_reference` (pack_id, version, pack_hash),
- `inputs_provided`,
- `outputs_produced`,
- optional per-component breakdown with `clause_ref`,
- optional signature by the executor.

---

### APIs (simplified, optional)

UC3 does **not** mandate a single discovery protocol. A registry (or any distribution channel) can serve Policy Packs; recipients can verify and run them offline.

If a network needs a discovery interface, a minimal surface is:

| Method | Path | Purpose |
|---|---|---|
| GET | `/.well-known/ies/policy-registry` | endpoints + supported pack schemas/profiles |
| GET | `/v1/packs/{pack_id}/{version}` | fetch a specific Policy Pack |
| GET | `/v1/packs?jurisdiction_code=…&pack_type=…&effective_on=…` | optional filtered discovery (implementation-defined) |
| POST | `/v1/validate-pack` | run schema + test vector validation (conformance kit endpoint) |
| POST | `/v1/execute` | deterministic evaluation (optional, if offering execution as a service) |

Dynamic tariff **signals** (if used) can be exposed separately:

| Method | Path | Purpose |
|---|---|---|
| GET | `/v1/signals/{pack_id}?from=…&to=…` | fetch time-series points bound to a pack/profile |

Error envelope:
```json
{
  "error": {
    "code": "POLICY_NOT_FOUND",
    "message": "No policy matched the query",
    "details": { "pack_id": "…", "date": "…" }
  }
}
```
## Implementation Guide

For pilot-specific implementation details, user journeys, timeline, and demo plan, see:  
`implementation-guides/03_energy_policy_as_code/PILOT.md`
