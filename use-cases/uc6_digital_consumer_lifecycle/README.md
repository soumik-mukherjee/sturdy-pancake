# UC6 — Digital Consumer Lifecycle Management
**Grid-connected Prosumer Onboarding & Authoritative Linkage**  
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
| **Use Case ID** | UC6 |
| **Use Case Name** | Digital Consumer Lifecycle Management |
| **Category** | Consumer Services & Identity |
| **Status** | Active |

---

## Use Case Narrative

Prosumer onboarding and consumer lifecycle changes (new connection, transfer, meter changes, role changes from consumer to prosumer) are slow and error-prone because identity proofing, premise mapping, connection issuance, and meter assignment are handled in disconnected systems and often reconciled manually. The result is weak, non-verifiable linkage between who the consumer is, where power is delivered, which service connection is active, which meter is installed, what the consumer is allowed to do, and what they have consented to share.

For prosumers, the gap is amplified: asset-linked activation (e.g., rooftop solar net-metering), export limits, and eligibility depend on clean identity–premise–connection–meter linkage, but these linkages are often implicit, duplicated, or overwritten without history.

Digital Consumer Lifecycle Management defines the end-to-end digital workflow to onboard and activate a grid-connected prosumer. It covers application intake, customer profile creation, premise mapping, service-connection issuance, meter assignment, consent capture, optional asset linkage, and service activation with minimal manual intervention. It establishes a verifiable linkage between identity, premise, service connection, metering, and consent as an authoritative master record.

The use case digitises the journey from application to energisation, enabling online submissions, digital KYC or equivalent verification, and explicit consent capture at the point of onboarding. It automates feasibility checks, load sanctioning, work order generation, and commissioning steps, with integration to GIS for premise mapping and to utility systems for customer master creation, billing setup, and meter inventory updates.

Consumer-related information is represented as an **Energy Credential**: a structured, portable profile including verified attributes, premise/connection references, meter identifiers, role type (consumer, producer, or both), and consent states. Where relevant, it can reference owned assets that affect service configuration.

### Outcomes
- **Primary outcome:** Faster, lower-friction connection provisioning with a clean, verifiable master record of identity–premise–connection–meter–consent, reducing reconciliation, preventing duplicate or incorrect mappings at source, and improving first-time-right onboarding
- **Secondary outcome:** A reusable trust and consent foundation for downstream services, including consented data sharing, portability of customer credentials across applications, faster service resolution, and accurate eligibility targeting for subsidies and benefit schemes

---

## Applicability of IES

Onboarding and lifecycle updates span multiple systems: identity verification rails, GIS/service points, CIS/billing states, meter inventory and MDMS events, and optional prosumer activation workflows. Without a shared linkage and consent foundation, integrations become bespoke and dispute-prone.

IES is **not** a replacement for CIS/GIS/MDMS. Those remain systems of record. IES provides the **protocol + schema + assurance layer**: standard identifiers, versioned linkage (no silent overwrites), consent artefacts, policy-as-code validation gates, and tamper-evident audit receipts.

### Before IES vs After IES (Value Delivered)

| Lifecycle Step / Pain Point | Before IES | After IES (with IES) | Where IES Specifically Adds Value |
|---|---|---|---|
| Application intake | Paper/forms/portal fragmentation; unclear status | Standard digital intake + status callbacks | Standard workflow states + APIs |
| Identity proofing | Manual checks; repeated KYC across services | Reusable verifications + portable claims | Identity verification pathways + credential claims |
| Premise mapping | Unstandardised addresses; duplicates; weak geo | Match-or-create with GIS linkage + standard premise entity | Premise resolution workflow + canonical premise schema |
| Connection issuance | Disconnected steps; manual reconciliation | Standardised linkage from application → connection | Standard linkage records + integration patterns |
| Meter assignment | Inventory/MDMS/CIS mismatch; overrides without history | Authoritative meter linkage with commissioning trace | MDMS integration + versioned linkage records |
| Role change to prosumer | Solar activation requires coordinated system updates | Structured role change + asset reference + policy validation | Credential role attributes + Policy-as-Code gates |
| Consent capture | One-off forms; weak scope/validity/revocation evidence | Standard consent artefacts with revocation + audit | Consent schema + audit receipts |
| Lifecycle changes (transfer, move-in/out, tariff change, meter swap) | Overwrites and inconsistencies across systems | Versioned change history with effective dates and reason codes | Versioned linkage records + change trail |
| Downstream service onboarding | Each service repeats verification and mapping | Minimum-disclosure proofs + reuse of credentials | Credential portability + consent-based sharing |
| Audit and disputes | Hard to prove what was verified, when, and under what rule | Receipts bind evidence, versions, and timestamps | Tamper-evident receipts + trace IDs |
| Data quality governance | Reactive cleanup; inconsistent master data | Preventive validation at creation/update | Validation gates + conformance rules |

### IES Contribution
- **Energy Credential schema:** Portable, verifiable consumer profile with identity, premise, connection, meter, role, consent
- **Versioned linkage records:** Immutable history of linkage changes with reason codes and effective dates
- **Digital intake and status tracking:** Standard workflow states and status callbacks
- **Identity verification pathways:** eKYC integration, document verification, assisted fallback
- **Premise resolution:** Match-or-create workflow with GIS integration
- **CIS/Billing integration:** Connection creation/update and billing setup with standard interfaces
- **MDMS integration:** Meter assignment and commissioning linkage
- **Consent capture and management:** Scope, purpose, validity, revocation, audit trail
- **Audit receipts:** Verification, premise match, linkage, activation, updates

### Outside IES Scope
- Bulk legacy data migration across DISCOM
- Replacing CIS/GIS/MDMS platforms
- Redesigning physical field execution (only digitised evidence)
- Policy redesign (subsidy/tariff changes) and settlement redesign
- Multi-DISCOM national portability rollout (architect for it; pilot validates approach)

---

## Stakeholders

| Stakeholder | Role | Impact |
|---|---|---|
| **Consumer / Prosumer** | Applicant, credential holder, consent holder | Faster onboarding, transparent status, portable credential |
| **DISCOM Customer Services + Commercial** | Onboarding, eligibility, activation | Reduced reconciliation, faster cycle times, fewer disputes |
| **Portal / Workflow** | Intake and orchestration | Standard statuses, predictable integrations |
| **CIS / Billing** | Customer and billing state | Fewer duplicates, consistent lifecycle updates |
| **GIS / Service point owner** | Premise mapping | Standard match-or-create, improved premise quality |
| **MDMS / AMI + Metering Ops** | Meter assignment and commissioning | Standard interfaces, fewer ad-hoc reconciliations |
| **Regulator / program owners** | Oversight | More reliable linkage signals, auditability |
| **Third-party services** | Downstream consumers (consent-gated) | Minimum disclosure proofs, reduced repeat KYC |

---

## Key Performance Indicators
- **End-to-end onboarding cycle time** (submission to energisation)
- **First-time-right linkage rate** (target >90%)
- **Duplicate rate** for party and premise (target <2%)
- **Digital completion rate** (target >70% excluding mandatory field cases)
- **Consent evidence completeness** (target >95%)
- **Meter assignment accuracy** (target >95%)
- **Lifecycle update turnaround** (24–72 hours for digital cases)
- **Downstream reuse count** (consented credential reuse)

---

## Architecture Overview

### Actors and Connections
![UC6 Actors Diagram](../../implementation-guides/06_digital_consumer_lifecycle_management/images/uc6-actors.svg)

### Sequence Flow
![UC6 Sequence Flow](../../implementation-guides/06_digital_consumer_lifecycle_management/images/uc6-sequence-flow.svg)

---

## Data Models and Standards

### Core Entities
- **Energy Credential:** Portable consumer profile with verified identity, premise, connection, meter, role, consent states
- **Linkage Record:** Versioned record of Identity → Premise → Connection → Meter → Asset (optional) with effective dates and reason codes
- **Application:** Onboarding request with status tracking
- **Identity Verification Result:** eKYC or document verification outcome with trace_id
- **Premise:** Standardised address, geo-coordinates, service point reference
- **Connection:** Service connection ID, load sanctioned, tariff category
- **Meter:** Meter ID, type, commissioning date, MDMS reference
- **Consent Artefact:** Scope, purpose, validity, grant/revoke timestamps, trace_id
- **Audit Receipt:** Immutable record of verification, linkage, activation, updates

### Standards Referenced
- Identity verification: eKYC (Aadhaar-based where permitted), document verification standards
- Premise geocoding: Standard address formats, geo-coordinate precision
- Consent management: DPDP Act 2023 compliant
- Versioning: Linkage version increments with reason codes
- Audit trail: Cryptographic receipts with trace IDs

---

## Implementation Guide

For pilot-specific implementation details, user journeys, timeline, and demo plan, see:  
[UC6 Implementation Guide](../../implementation-guides/06_digital_consumer_lifecycle_management/PILOT.md)
