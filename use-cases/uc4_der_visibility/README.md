# UC4 — DER Visibility - DRAFT - To be Finalized
**Standardised Registry & Commercial Data Exchange**  
**India Energy Stack (IES)**

---

## Table of Contents
- [Overview](#overview)
- [Use Case Narrative](#use-case-narrative)
- [Applicability of IES](#applicability-of-ies)
- [Stakeholders](#stakeholders)
- [Key Performance Indicators](#key-performance-indicators)
- [Architecture Overview](#architecture-overview)
- [Data Models and Standards](#data-models-and-standards)
- [Implementation Guide](#implementation-guide)

---

## Overview

| Field | Value |
|---|---|
| **Use Case ID** | UC4 |
| **Use Case Name** | DER Visibility |
| **Category** | Grid Operations & Planning |
| **Status** | Active |

---

## Use Case Narrative

System operators and DISCOMs need reliable visibility of distributed energy resources (DERs) to support grid planning, commercial settlement, and regulatory reporting. Today, DER data is fragmented across DISCOM portals with inconsistent formats, identifiers, and completeness. Linkages between **Consumer identity**, **premise**, **service connection**, **meter**, and **DER asset** are often weak or non-portable, which makes verification expensive and dispute-prone. For schedule-based commercial exchange (e.g., SLDC–DISCOM interactions), processes still rely heavily on email, spreadsheets, and portals, leading to slow reconciliation and long settlement cycles. Regulatory reporting inherits the same fragmentation, creating inconsistent submissions and poor comparability across utilities.

UC4 enables a federated, standardised approach to DER registration and commercial exchange. It establishes a consistent **DER registry model** (installation → connection → device hierarchy), strengthens verifiable linkage from consumer-to-asset via **Energy Credentials**, and supports machine-to-machine commercial exchanges (including schedule and settlement-adjacent datasets) with validation, acknowledgements, and traceability. Utilities continue to maintain their own systems of record; interoperability is achieved through canonical schemas, standard APIs, and audit-ready receipts—without requiring a centralised database.

### Outcomes
- **Primary:** Standardised DER registry with verified **Consumer → Premise → Connection → Meter → DER Asset** linkage enabling interoperable commercial transactions and reporting
- **Secondary:** Machine-to-machine schedule exchange between SLDCs and DISCOMs, reducing reconciliation burden and improving auditability
- **Tertiary:** More complete, comparable DER datasets for planning, oversight, and programme/market enablement

---

## Applicability of IES

DER visibility is inherently cross-utility and cross-state. Point integrations between portals do not scale; the costs show up as delayed settlement, manual reporting, and planning blind spots. IES provides the **protocol + schema + trust rails** that make DER data standardised, exchangeable, and auditable—while allowing utilities to retain control of their data and processes.

### Before IES vs After IES (Value Delivered)

| Registry / Exchange Step / Pain Point | Before IES | After IES (with IES) | Where IES Specifically Adds Value |
|---|---|---|---|
| DER registry format | DISCOM-specific portals and spreadsheets; inconsistent fields | Canonical DER registry payloads | Canonical schemas + standard APIs |
| Identifier fragmentation | No persistent IDs across systems; duplicates common | Unique persistent IDs for installations/devices | Identifier standards + registry primitives |
| Consumer-to-DER linkage | Weak/partial linkage; non-portable verification | Verifiable Consumer → Premise → Connection → Meter → DER linkage | Energy Credentials + consent + audit trail |
| Onboarding verification | Manual checks and repeated KYC-like validation | Reusable verifiable credential-based checks | Credential verification + standard claims |
| Schedule/commercial exchange | Email/Excel/portals; manual reconciliation | Machine-to-machine schedule exchange with acknowledgements | Exchange APIs + validation + trace IDs |
| Validation and data quality | Errors found late; missing fields hard to detect | Validation at ingestion with structured error codes | Validation gate + conformance rules |
| Audit and disputes | Hard to prove what was submitted/used and when | Receipts with hashes, versions, timestamps | Tamper-evident receipts + audit linkage |
| Regulatory submissions | Ad-hoc templates; low comparability | Standardised, versioned reporting schemas | Reporting schemas + attestation |
| Cross-utility comparability | High analyst effort to normalize | Comparable-by-default datasets | Canonical definitions + conformance kit |
| Policy enforcement (net metering/export limits) | Implemented inconsistently across systems | Consistent policy evaluation support | Policy-as-Code rulebooks |
| Ecosystem scaling (aggregators/programmes) | Slow due to custom integrations | Faster onboarding and verification at scale | Standard schemas + credentials + conformance |

### IES Contribution
- **Canonical DER registry schemas:** Installation → AC Connection → Device hierarchy
- **Consumer Energy Credentials:** Consumer → Premise → Connection → Meter → DER Asset linkage with consent and audit trail
- **Policy as Code** for net metering limits and export restrictions
- **Schedule exchange APIs** with validation, acknowledgements, and trace IDs
- **Regulatory reporting schemas** with versioning and attestation
- **Conformance kit:** Validator, test vectors, certification checklist

### Outside IES Scope
- DISCOM internal solar portals and installation workflows
- Real-time operational telemetry and control systems (SCADA, dispatch, AGC)
- DSM calculations and dispute resolution
- Inverter firmware, installer certification programs
- SLDC operational decisions and dispatch algorithms

---

## Stakeholders

| Stakeholder | Role | What they get | Impact |
|---|---|---|---|
| **DISCOMs** | Publish DER installation + linkage data; submit schedule data | Standardised exchange and reduced reporting burden | Faster settlement, cleaner data |
| **System Operators (SLDC/RLDC)** | Consume schedule + registry data; coordinate settlement | Machine-to-machine exchange and aggregated DER view | Better planning, faster settlement |
| **Consumers/Prosumers** | Provide consent; hold portable consumer energy credentials | Portability and program participation | Easier participation, portability |
| **Aggregators** | Verify credentials and DER capacity | Reduced verification burden; scale onboarding | Lower cost, faster scaling |
| **Regulators (SERC/CERC)** | Receive standardised, versioned submissions | Improved oversight and comparability | Better regulatory oversight |

---

## Key Performance Indicators
- **DER registry coverage** (target: >80% of installations captured with complete fields)
- **Consumer credential linkage completeness** (target: >90% of registrations)
- **Schedule exchange adoption** (API submissions vs legacy methods)
- **Regulatory reporting automation** (portion of submissions using IES schemas)
- **Data quality score** (completeness + consistency across DISCOMs)

---

## Architecture Overview

### Actors and Connections
![UC4 Actors Diagram](../../implementation-guides/04_der_visibility/images/uc4-actors.svg)

### Sequence Flow
![UC4 Sequence Flow](../../implementation-guides/04_der_visibility/images/uc4-sequence-flow.svg)

---

## Data Models and Standards

### Core Entities
- **DER Installation:** Unique ID, capacity, technology type, commissioning date, location
- **DER Device:** Inverter specs, model, manufacturer, serial number
- **AC Connection:** Grid connection point, export/import limits
- **Consumer Energy Credential:** Verified linkage Consumer → Premise → Connection → Meter → DER Asset
- **Schedule Data:** Generation, export, import for billing period
- **Regulatory Report:** Aggregated DER statistics with attestation

### Standards Referenced
- DER hierarchy: AEMO DER Register model (three-level hierarchy)
- Communication protocols: IEEE 2030.5 (SEP 2.0), IEC 61850-7-420
- Identifier standards: Unique persistent IDs for installations and devices
- Consent management: DPDP Act 2023 compliant

### International Precedents
- AEMO DER Register (Australia)
- UK Demand Flexibility Service
- Germany Marktstammdatenregister (MaStR)

---

## Implementation Guide

For pilot-specific implementation details, user journeys, timeline, and demo plan, see:  
[UC4 Implementation Guide](../../implementation-guides/04_der_visibility/PILOT.md)
