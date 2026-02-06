# IES Implementation Guides (Pilot Scope)

This directory contains **pilot-specific implementation guides** for the India Energy Stack (IES). Each implementation guide focuses on the pilot scope, timeline, participants, success metrics, and demo plans for a specific use case.

For **generalized use case descriptions** (problem statements, user journeys, architecture), see the [Use Cases](../use-cases/) directory.

---

## Implementation Guides

### UC2 — Regulatory Data Exchange Pilot
**Pilot Target:** March 2026 (12-week implementation, 8-week operation)  
**Participants:** 2–3 DISCOMs + 1 pilot SERC  
**Key Deliverables:** Standardised schemas, validation gate, analytics interface, Regulatory GPT

**[View UC2 Pilot Implementation Guide →](./02_regulatory_data_exchange/PILOT.md)**  
**[View UC2 Use Case Description →](../use-cases/uc2_regulatory_data_exchange/README.md)**

---

### UC3 — Energy Policy as Code Pilot
**Pilot Target:** March 2026 (6-week pilot)  
**Participants:** 1 policy owner team + 2–3 DISCOMs  
**Key Deliverables:** One policy pack end-to-end, versioned execution, conformance kit

**[View UC3 Pilot Implementation Guide →](./03_energy_policy_as_code/PILOT.md)**  
**[View UC3 Use Case Description →](../use-cases/uc3_energy_policy_as_code/README.md)**

---

### UC4 — DER Visibility Pilot
**Pilot Target:** February 2026 (8-week pilot)  
**Participants:** 2–3 pilot DISCOMs + 1 SLDC  
**Key Deliverables:** DER registry, consumer credentials, schedule exchange APIs

**[View UC4 Pilot Implementation Guide →](./04_der_visibility/PILOT.md)**  
**[View UC4 Use Case Description →](../use-cases/uc4_der_visibility/README.md)**

---

### UC5 — Consumer Side Flexibility Pilot
**Pilot Target:** March 2026 (6-week pilot)  
**Participants:** 1 DISCOM + ~1,000 consumers + app/aggregator  
**Key Deliverables:** Program catalogue, dispatch events, verification, settlement

**[View UC5 Pilot Implementation Guide →](./05_consumer_side_flexibility/PILOT.md)**  
**[View UC5 Use Case Description →](../use-cases/uc5_consumer_side_flexibility/README.md)**

---

### UC6 — Digital Consumer Lifecycle Management Pilot
**Pilot Target:** March 2026 (8-week pilot)  
**Participants:** 1 pilot DISCOM  
**Key Deliverables:** Energy Credential issuance, versioned linkage, lifecycle updates

**[View UC6 Pilot Implementation Guide →](./06_digital_consumer_lifecycle_management/PILOT.md)**  
**[View UC6 Use Case Description →](../use-cases/uc6_digital_consumer_lifecycle/README.md)**

---

## Structure

Each implementation guide contains:
- **Pilot Scope:** What's in scope and out of scope for the pilot
- **Pilot Definition:** Participants, scale, duration, data strategy
- **Success Metrics:** Quantitative and qualitative success criteria
- **Implementation Timeline:** Week-by-week deliverables and owners
- **Demo Plan:** Demo narrative and minimum artifacts
- **Technical Integration Points:** System integrations required
- **Draft Data Models and APIs:** Example schemas and API endpoints
- **Risk Mitigation:** Risks and mitigation strategies
- **Next Steps:** Post-pilot scale-up plans

---

## Note on Legacy README Files

The original README.md files in each implementation guide directory contain the full use case description combined with pilot details. New implementations should reference:
1. **Use case description:** [../use-cases/](../use-cases/)
2. **Pilot implementation:** PILOT.md files in this directory

---

## Related Directories

- **[Use Cases](../use-cases/)** - Generalized use case descriptions
- **[Architecture](../architecture/)** - Core IES architecture concepts and building blocks
