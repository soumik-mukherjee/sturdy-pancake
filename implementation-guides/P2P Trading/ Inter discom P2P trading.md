# Inter-Discom P2P Energy Trading: India Context

> **Full specification for P2P trading:** [DEG - P2P trading.md](https://github.com/Beckn-One/DEG/blob/main/docs/implementation-guides/v2/P2P_Trading/P2P_Trading_implementation_guide_DRAFT.md)

> **Specification for inter Discom P2P trading:** [DEG - Inter Distributor P2P trading.md](https://github.com/Beckn-One/DEG/blob/main/docs/implementation-guides/v2/P2P_Trading/Inter%20energy%20retailer%20P2P%20trading_draft.md)

This document provides contextualization for inter-discom P2P energy trading.

In India, the **Discom** (Distribution Company) combines both roles defined in the main specification:

| Main Spec Actor | India Equivalent |
|-----------------|------------------|
| Energy retailer (consumer-facing) | Discom |
| Energy distribution company (wire/infra) | Discom |

Therefore, the actor set simplifies to:

| # | Actor | Examples |
|---|-------|----------|
| 1 | **Discom(s)** | BSES, Tata Power, MSEDCL, BESCOM, etc. |
| 2 | **Buyer** | Prosumer consuming P2P energy |
| 3 | **Seller** | Prosumer producing P2P energy |
| 4 | **Trade platform(s)** | Consumer-facing apps |
| 5 | **Trade exchange(s)** | Permissioned ledger operator |

---

## Overall Flow (India)

```mermaid
sequenceDiagram
    autonumber
    participant S as Seller (P1)
    participant B as Buyer (P7)
    participant TP as Trade Platform
    participant TE as Trade Exchange
    participant DA as Discom A
    participant DB as Discom B
    participant BBPS as BBPS

    rect rgb(230, 245, 255)
    note over S,TE: Phase 1: Trade Placement
    S->>TP: Initiate trade
    B->>TP: Accept trade
    TP->>TE: Submit signed contract
    TE->>TE: Record on ledger
    TE->>DA: Notify (visibility)
    TE->>DB: Notify (visibility)
    end

    rect rgb(230, 255, 230)
    note over S,DB: Phase 2: Trade Delivery
    S->>DA: Inject energy at scheduled time
    DA->>DA: Grid security check
    B->>B: Consume energy
    end

    rect rgb(255, 245, 230)
    note over TE,DB: Phase 3: Trade Verification
    TE->>DA: Request meter data (P1)
    TE->>DB: Request meter data (P7)
    DA-->>TE: Signed meter data
    DB-->>TE: Signed meter data
    TE->>TE: Verify & mark complete
    end

    rect rgb(255, 230, 230)
    note over S,BBPS: Phase 4: Financial Settlement (BBPS)
    TP->>BBPS: Raise invoice to buyer
    BBPS->>B: Bill notification
    B->>BBPS: Pay invoice
    BBPS->>S: Payment to seller
    end

    rect rgb(245, 230, 255)
    note over DA,DB: Phase 5: Wheeling & Declaration
    DA->>S: Wheeling charges (via bill)
    DB->>B: Wheeling charges (via bill)
    TE->>DA: Declare P2P trades
    TE->>DB: Declare P2P trades
    end

    rect rgb(255, 240, 245)
    note over DA,DB: Phase 6: Enforcement (if default)
    alt Buyer defaults on BBPS payment
        BBPS->>TP: Payment overdue
        TP->>DB: Notify default
        DB->>B: Enforcement action
    end
    end
```

---
## Settlement Mechanisms for India

### Option A: Clearing House Model

**Flow:**
1. Buyer deposits funds with clearing house at trade placement (or later for future trades)
2. Clearing house holds funds in escrow
3. After trade verification, clearing house releases funds to seller

**India context:** Would require setting up new infrastructure or partnering with existing clearing corporations (e.g., CCIL, ICCL).

---

### Option B: Money Block / Escrow Model

**Flow:**
1. At trade placement, buyer's bank blocks funds in their account
2. Funds remain blocked until delivery confirmation
3. On verification, blocked funds released and transferred to seller

**India context:** UPI and IMPS support pre-authorization. RBI guidelines on escrow accounts would apply.

---

### Option C: Prepaid Model

**Flow:**
1. Prosumers pre-fund their smart meter with a balance
2. After trade verification, buyer's balance debited via discom billing infrastructure
3. Seller credited via their discom's bill (as credit/adjustment)
4. Inter-discom settlement happens separately

**India context:** Aligns with prepaid meter initiatives under smart meter rollout programs.

---

### Option D: BBPS (Recommended for India)

**Flow:**
1. Seller (or platform) registers as BBPS biller
2. After trade verification, invoice raised to buyer via BBPS
3. Buyer pays via any BBPS-enabled channel (UPI, net banking, etc.)
4. Payment flows to seller (directly or via platform)
5. On default, discom notified for enforcement

**India context:** Leverages existing NPCI infrastructure. Familiar UX. Handles small ticket sizes well.

| Sub-option | Description |
|------------|-------------|
| **Seller as Biller** | Individual prosumers register as BBPS billers (platform assists with KYC) |
| **Platform as Biller** | Trade platform registers as BBPS biller, handles collection and disbursement |

---



