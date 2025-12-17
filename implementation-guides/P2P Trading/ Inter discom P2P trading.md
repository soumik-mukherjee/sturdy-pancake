# P2P Energy Trading 

Inter-energy retailer peer-to-peer (P2P) trading between prosumers from different retailers, with each retailer and utility maintaining routine operations.

## Key Scenario

Prosumer P1 (Meter M1, Retailer A) sells electricity to Prosumer P7 (Meter M7, Retailer B).

---

## Core Constraints

1. **Physical Settlement**: "If P1 produces 10 kWh and P7 consumes 10 kWh on connected grids, energy 'settles' physically" regardless of contracts—only financial resolution needed.

2. **Bill Collection Risk**: P2P trading must not worsen existing collection challenges.

3. **Minimal Actors**: Fewer participating systems accelerates adoption.

---

## Model I - Direct Settlement Architecture

### Six Key Actors

| Actor | Role |
|-------|------|
| Energy Retailers | Consumer-facing |
| Energy Distribution Companies | Infrastructure operators |
| Buyers | Energy consumers |
| Sellers | Energy producers |
| Trade Platforms | Consumer interfaces |
| Trade Exchanges | Permissioned ledger operators |

---

## Six-Phase Process

### Phase 1: Trade Placement

- Prosumers initiate trades specifying:
  - Delivery windows
  - Quantities
  - Prices
  - Meter IDs
- Contracts digitally signed using exchange-issued certificates
- Recorded on trade exchange ledger with utility visibility

### Phase 2: Trade Delivery

- Seller injects energy at scheduled time
- Distribution utility validates grid stability
- Buyer consumes during delivery window

### Phase 3: Trade Verification

- Exchange retrieves digitally signed meter data from retailers
- Confirms delivery matches contract terms
- Marks trade complete

### Phase 4: Financial Settlement

Four settlement options:

| Option | Description | Pros/Cons |
|--------|-------------|-----------|
| **Option A - Clearing House** | Intermediary holds buyer funds, releases upon confirmation | Familiar but creates timing complications for future-dated trades |
| **Option B - Money Block/Escrow** | Funds blocked at placement, released on delivery | Works for immediate trades but complex for 15-60 day horizons |
| **Option C - Prepaid Model** | Prosumers pre-fund smart meters; all purchases debited against regular bills using exchange data | — |
| **Option D - Country-Specific Rails** | (e.g., BBPS in India) | Two sub-options below |

**Option D Sub-options:**
- **C1**: Seller registers as biller, presents invoices
- **C2**: Platform registers as biller, collects and credits seller

### Phase 5: Wheeling Charges and Declaration

- Utilities charge wheeling fees on regular bills
- Buyers declare P2P trades to prevent double-billing
- Sellers declare trades to prevent dual payments
- Retailers verify ledger before charging for same meter/timeframe

### Phase 6: Enforcement

Prosumers consent to retailer/utility enforcement including:
- Fines
- Suspension
- Disconnection for defaults

---

## Contract Modification Framework

### Pre-Delivery Changes

Either party requests modifications; trade exchange records changes with penalty to requester.

### Settlement Rules

| Scenario | Resolution |
|----------|------------|
| **Under-delivery** | Buyer pays actuals; seller penalized |
| **Under-consumption** | Open question regarding payment |
| **Over-delivery/consumption** | Settles with retailer at standard rates |
| **Tolerance bands** | Minor deviations (±10%?) settle without penalty |

---

## Open Questions

1. Which settlement mechanism and rationale?
2. Smart meter data latency constraints?
3. Cross-retailer enforcement mechanisms?
4. Allow long-horizon trades (T+30, T+60)?
5. Regulatory structure for multiple exchanges?
6. Partial fulfillment: all-or-nothing model?
