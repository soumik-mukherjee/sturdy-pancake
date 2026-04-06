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

The architecture defines core data structures and interaction patterns that can be used to build data exchange systems. It does not define a specific platform or service.  The common data structures allow for interoperability between different systems.  Data may be exchanged using different mechanisms such as verifiable credentials including data digests, tariff or other policy packages available over open directories, stream of realtime data exchange using open protocols like BECKN, MQTT or REST APIs + Webhooks.

The data exchange may happen over public directories or private inter party exchange.  Public directories allow for open data or catalogues to be posted by relevant authorities and consumed by anyone at any time without needing additional authorisation.  Private exchange requires participants to be authenticated and authorised to exchange data.  Public data could be used for data such as policy or tariff definitions, open data, or data that is required to be shared publicly by regulation.  Private data exchange may be used for data such as consumer data, grid data, or data that is required to be shared privately by regulation.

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

**Access mechanism:** Access to the data is granted by the custodian to the data accessor based on the license terms URL.  The data accessor can then access the data from the custodian's data store.  In some scenarios, custodians may choose to make the directory entry public, but deploy access control on the data access.  Where the data is small, for example a tariff package, the data may be included in the directory entry itself.

**Discovery mechanism:** All public data is cacheable and accessible publicly.  To make the discovery of data easier - catalog files may be published by custodians in DeDi with URLs pointing to the catalog file.  This can be cached and indexed by any search and access mechanism such as web search or BECKN discovery.

**Trust model:** Content hashes over data objects, issuer digital signatures, public key lookup via directories. No central trust authority — verification is portable and deterministic.

**Data custodianship:** The entity with authority over the data hosts it and publishes its metadata to the directory. Policy publishers host policy packs. Regulators host public disclosure objects. DISCOMs host DER registry entries. Directory operators maintain the discovery index following IES directory specifications.

**Revocation and expiry:** Data objects may be revoked or expired by the custodian.  The revocation or expiry information is published to the directory.  The data accessor can then check the directory for revocation or expiry information before accessing the data.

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
Above diagram shows streaming data exchange over BECKN network.  Data exchange as a credential is as a credential pull into a wallet.  REST APIs with webhooks or MQTT may also be used for data exchange where necessary.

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

### Autorisation for private data exchange

Private data exchange requires explicit authorisation before exchange of data.  Various authorisation schemes may be used based on the business requirements:

* When exchanging data as a credential, for example when importing into DigiLocker, the credential pull and sharing shall follow the standard OIDC flows.  The credentials are signed by the issuer and can be verified by the verifier.
* When exchanging the data over a private network, such as a BECKN network - the exchanging parties shall be known based on the network onboarding and may exchange data based on the trust established during onboarding.
* When exchanging data over a public network, other authorisation mechanisms such as OAuth shall be used to establish trust.

Where necessary, the data is signed by the provider and provided under explicit and informed consent of the data owner.  Where aggregated data is necessary to be shared for grid management, the data shall be anonymised, aggregated, minimised or appropriately masked to protect the identity of the original data owner and the data shall be deemed to then be owned by the appropriate utility or grid operator.  The dyanmic data masking requirements and further data use or sharing shall be defined in the data sharing agreement.

Sensitive data shall be shared over secure networks or appropriately secure channels.  Utilities shall follow the principle of sharing data to known authorised recipient where possible rather than return to requestor model to ensure malicious actors cannot access sensitive data.

## Use case models

### Policy as Code — Public Discovery Flow

Policy as code may be used to capture tariff policies including slab based billing, time of day tariffs, deviation penalties, or other complex tariff structures.  Code may also be used to set requirements on report frequency, data quality, or other data exchange parameters.  Policy may be published by regulators, utilities, or other entities.  Policy may be consumed by apps, agents, or other entities.  Policy may be published in public data exchange or provided dynamically during private data exchange.


### Disclosure — Public Access Flow

Disclosures are derived from accepted private filings and published to the public data exchange.  The derivation may require data aggregation or anonymisation to support dynamic data masking requirements.  It is strongly recommended to capture these policies as policy objects that are published to the public data exchange.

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

---
# Appendix : P2P trade representation in data exchange
P2P trading represents a new paradigm in energy consumption where consumers can trade energy with each other.  This is enabled by the availability of smart meters and the ability to measure and record energy consumption in real-time.  The trade is entered in trading platforms that are separate from the utilities.  The trade is aligned with the utilties and the committed trades must be reconciled with actual consumption and injection for the purposes of trade settlement and utility billing.

To capture energy trade commitments like Peer-to-Peer (P2P) trading within the OpenADR 3.1.0 framework, we extend the payloadType and attributes to represent the commitments as events.  These can then be corelated to the actual consumption and injection data in energy reports for the purposes of trade settlement and utility billing.  The settlement can be captured within the annotated energy reports itself.

Schema Extension Details
*New Payload Types* :

* *TRADE_COMMITMENT_EXPORT*: Represents a volume of energy the consumer is committed to exporting (P2P).
* *TRADE_COMMITMENT_IMPORT*: Represents a volume of energy the consumer is committed to importing (P2P).

*New Attributes (Metadata)*:

* *TRADE_ID*: A unique identifier for the P2P transaction to link buyers and sellers.
* *P2P_PARTICIPANT_ID*: Masked ID of the trading counterparty.

The attributes can be added to events and when reconciling the actual data - they could annotate the energy reports to enable trade settlement and utility billing.  The billing computation itself could be facilitated via trariff captured as policy document published by the appropriate authority in a public data exchange.

OpenADR 3.1.0 Extended Event: P2P Trade Commitments
This event combines native PRICE and LIMIT signals with our new TRADE_COMMITMENT extensions for tomorrow.

```JSON
{
  "objectType": "EVENT",
  "programID": "prog-p2p-trading-2026",
  "eventName": "Tomorrow_P2P_Trade_Schedule",
  "priority": 0,
  "payloadDescriptors": [
    {
      "objectType": "EVENT_PAYLOAD_DESCRIPTOR",
      "payloadType": "PRICE",
      "units": "KWH",
      "currency": "INR"
    },
    {
      "objectType": "EVENT_PAYLOAD_DESCRIPTOR",
      "payloadType": "EXPORT_CAPACITY_LIMIT",
      "units": "KW"
    },
    {
      "objectType": "EVENT_PAYLOAD_DESCRIPTOR",
      "payloadType": "TRADE_COMMITMENT_EXPORT",
      "units": "KWH"
    },
    {
      "objectType": "EVENT_PAYLOAD_DESCRIPTOR",
      "payloadType": "TRADE_COMMITMENT_IMPORT",
      "units": "KWH"
    }
  ],
  "intervals": [
    {
      "id": 100,
      "intervalPeriod": {
        "start": "2026-04-01T14:00:00Z",
        "duration": "PT2H"
      },
      "payloads": [
        { "type": "PRICE", "values": [10.50] },
        { "type": "EXPORT_CAPACITY_LIMIT", "values": [5.0] },
        { "type": "TRADE_COMMITMENT_EXPORT", "values": [3.0] }
      ],
      "attributes": [
        { "type": "TRADE_ID", "values": ["TXN-9988-ABC"] },
        { "type": "P2P_PARTICIPANT_ID", "values": ["COUNTERPARTY_MASK_88"] }
      ]
    },
    {
      "id": 101,
      "intervalPeriod": {
        "start": "2026-04-01T16:00:00Z",
        "duration": "PT1H"
      },
      "payloads": [
        { "type": "PRICE", "values": [8.00] },
        { "type": "TRADE_COMMITMENT_IMPORT", "values": [2.0] }
      ],
      "attributes": [
        { "type": "TRADE_ID", "values": ["TXN-9989-XYZ"] }
      ]
    }
  ]
}
```

---
# Appendix : DER visibility related data exchange

For DER visibility - 3 aspects are required:
1. Catalogue of DER assets
2. Telemetry data from resources related to energy and quality of operation
3. Aggregate reports for analysis and planning

All these can be realised as cases of data exchange.  The 1st two uses need a private data exchange, while the 3rd may sometimes use a public data exchange.

The list of DER assets and their details could be obtained via API end points.

Consistent with OpenADR 3.0, this could be via below APIs
* GET /resources - return a list of all resources with high level details
* GET /resources/{resourceId} - return details of a specific resource
* POST /resources/{resourceId} - update details of a specific resource
* DELETE /resources/{resourceId} - delete a specific resource

The resource addition and deletion can be performed by utilities. The GET APIs are available to all authorized users to support resource discovery and visibility.

#### Federated Architecture
A power distribution network can be seen as a tree, with higher-level grids composed of lower-level grids leading to final connections via a hierarchy of stations, sub-stations, transformers, etc. Resource discovery follows a similar architecture for federating discovery across the ecosystem. When returning a list of resources via `GET /resources`, a `RESOURCE_TREE` may be returned with details of the tree provider, allowing for a composable and decentralized architecture. This approach enables both real asset registries and value-added services (defining virtual resources) to be easily observed.

#### Tree Levels
The network tree can be visualized and addressed via levels originating from the root or from meter connections. DERs are typically positioned at level `+1` from meters, while other grid resources may be at `meter -1`, `-2`, etc. Access rights and observability may be restricted to specific level ranges within a tree or sub-tree.

#### Data Security and Entitlements
Users see only the resources and details they are entitled to see. For example, some users may see only aggregated resources while others see individual components. This is enforced via access credentials, typically issued by tree root owners (e.g., GRIDINDIA) expressing access to a specific sub-tree. 

Key security principles include:
*   **Credential Federation**: Tree owners may accept credentials from parent trees (e.g., DISCOMs accepting GRIDINDIA-issued credentials) based on established trust rules.  The trust rules may limit access to certain levels and enforce DII requirements for safety, while allowing for transparency and visibility to authorized users.
*   **Access Constraints**: Credentials may limit access to a certain distance from the root or height from a leaf, or restrict visibility to specific tree levels.
*   **Data Masking**: Access terms define what data is visible, including masking or other Data Identification Information (DII) requirements for privacy.  The data visible is explictly allowed and not implicitly allowed.

BECKN protocol could be used as well to realise the DER discovery.

```mermaid
graph TD
    %% Distribution Node
    DN(("fa:fa-bolt<br/>Distribution Node"))

    %% House 1: EV Charger & Car
    subgraph H1 [House 1]
        H1_Main["fa:fa-house<br/>Residential"]
        EV_Charger["fa:fa-charging-station<br/>EV Charger"]
        EV_Car["fa:fa-car<br/>Electric Vehicle"]
        
        H1_Main --- EV_Charger --- EV_Car
    end

    %% House 2: Solar & AC
    subgraph H2 [House 2]
        H2_Main["fa:fa-house<br/>Residential"]
        Solar["fa:fa-solar-panel<br/>Solar Array"]
        AC["fa:fa-snowflake<br/>Air Conditioning"]
        
        H2_Main --- Solar
        H2_Main --- AC
    end

    %% House 3: Standard
    subgraph H3 [House 3]
        H3_Main["fa:fa-house<br/>Residential"]
    end

    %% Connections to Distribution Node
    DN --- H1_Main
    DN --- H2_Main
    DN --- H3_Main

    %% Styling
    style DN fill:#f9f,stroke:#333,stroke-width:4px
    style Solar fill:#ff9,stroke:#333
    style EV_Car fill:#9f9,stroke:#333
    style AC fill:#9ff,stroke:#333
```


Here is an example of GET /resources:

```JSON
[
  {
    "id": "res-h1-ev",
    "createdDateTime": "2026-03-31T10:00:00Z",
    "modificationDateTime": "2026-03-31T10:00:00Z",
    "objectType": "RESOURCE",
    "resourceName": "H1_EV_Charger",
    "venID": "ven-h1-res"
  },
  {
    "id": "res-h2-solar",
    "createdDateTime": "2026-03-31T10:05:00Z",
    "modificationDateTime": "2026-03-31T10:05:00Z",
    "objectType": "RESOURCE",
    "resourceName": "H2_Solar_Array",
    "venID": "ven-h2-res"
  },
  {
    "id": "res-h2-ac",
    "createdDateTime": "2026-03-31T10:07:00Z",
    "modificationDateTime": "2026-03-31T10:07:00Z",
    "objectType": "RESOURCE",
    "resourceName": "H2_AC_Unit",
    "venID": "ven-h2-res"
  }
]
```

Example of Federated Resource Discovery (India National Grid)

```JSON
[
  {
    "id": "grid-india-root",
    "createdDateTime": "2026-03-31T10:00:00Z",
    "modificationDateTime": "2026-03-31T10:00:00Z",
    "objectType": "RESOURCE",
    "resourceName": "India_National_Grid",
    "venID": "grid-india-01"
  },
  {
    "objectType": "RESOURCE_TREE",
    "treeName": "Northern_Regional_Grid",
    "treeUrl": "https://api.nrldc.in/ies/v1/resources",
    "owner": "NRLDC"
  },
  {
    "objectType": "RESOURCE_TREE",
    "treeName": "Southern_Regional_Grid",
    "treeUrl": "https://api.srldc.in/ies/v1/resources",
    "owner": "SRLDC"
  },
  {
    "objectType": "RESOURCE_TREE",
    "treeName": "Western_Regional_Grid",
    "treeUrl": "https://api.wrldc.in/ies/v1/resources",
    "owner": "WRLDC"
  },
  {
    "objectType": "RESOURCE_TREE",
    "treeName": "BESCOM_Distribution_Network",
    "treeUrl": "https://api.bescom.co.in/ies/v1/resources",
    "owner": "BESCOM"
  }
]
```

Here is an example of GET /resources/{resourceId}:


```JSON
{
  "id": "res-h2-solar",
  "createdDateTime": "2026-03-15T09:00:00Z",
  "modificationDateTime": "2026-03-15T09:10:00Z",
  "objectType": "RESOURCE",
  "resourceName": "H2_Solar_Array",
  "venID": "ven-h2-res",
  "attributes": [
    {
      "type": "LOCATION",
      "values": [12.9716, 77.5946]
    },
    {
      "type": "MAX_POWER_EXPORT",
      "values": [5.0]
    },
    {
      "type": "DESCRIPTION",
      "values": ["Residential PV Inverter with 1s telemetry capability"]
    }
  ]
}
``` 

The telemetry details can be seen as energy data exchange reports under a subscription model.  MQTT, REST API + Webhooks or BECKN could be used to deliver these reports.

Aggregated reports over a defined period could be shared as a file exchange.  For example, a utility may publish a daily report of all DER generation in a region for the purposes of planning.

Here is an example of a report that shows aggregation, actual measurements and estimated values:

```JSON
{
  "objectType": "REPORT",
  "reportName": "Hybrid_Telemetry_Audit",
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
      "payloadType": "GENERATION",
      "readingType": "SUMMED",
      "units": "KWH"
    }
  ],
  "resources": [
    {
      "resourceName": "TOTAL_COMMUNITY_LOAD",
      "description": "Aggregated sum of 3 residential houses (H1, H2, H3)",
      "intervals": [
        {
          "id": 101,
          "intervalPeriod": { "start": "2026-04-01T14:00:00Z", "duration": "PT30M" },
          "payloads": [
            { "type": "USAGE", "values": [45.20] } 
          ]
        }
      ]
    },
    {
      "resourceName": "H1_EV_Charger",
      "description": "Actual real-time charging telemetry",
      "intervals": [
        {
          "id": 101,
          "payloads": [
            { "type": "USAGE", "values": [2.15] }
          ]
        }
      ]
    },
    {
      "resourceName": "H2_Solar_Array",
      "description": "Estimated solar export due to local sensor timeout",
      "intervals": [
        {
          "id": 101,
          "payloads": [
            { "type": "GENERATION", "values": [0.85] },
            { "type": "DATA_QUALITY", "values": ["ESTIMATED"] }
          ]
        }
      ]
    }
  ]
}
```

## Resource Details Requirements

### OpenADR 3.0 Standard Attributes
OpenADR allows arbitrary _Attributes_ to be defined for a _Resource_. The standard specifically defines the following core attributes:

| Attribute Type | Expected Values | Description |
| :--- | :--- | :--- |
| `LOCATION` | `[lat, lon]` | Geographic coordinates following ISO 6709. |
| `DESCRIPTION` | `["String"]` | Human-readable context for the resource. |
| `MAX_POWER_EXPORT` | `[number]` | Maximum kW the resource can inject into the grid. |
| `MAX_POWER_IMPORT` | `[number]` | Maximum kW the resource can draw from the grid. |
| `PHASE` | `["PHASE_A", etc]` | The electrical phase connection (e.g., Phase A, B, or C). |

### Regional Context (e.g., California CSIP / Rule 21)
The following attributes are often mandated or suggested to support advanced grid management at a macro level via OpenADR:

| Attribute Type | Status | Context | Description |
| :--- | :--- | :--- | :--- |
| `LOCATION` | Mandatory | GPS Coordinates | Enables geospatial visibility and feeder mapping. |
| `PHASE` | Mandatory | Connectivity | Vital for managing phase imbalance and local voltage. |
| `MAX_POWER_EXPORT` | Mandatory | Nameplate Capacity | Physical safety limit defined in Interconnection Agreements. |
| `FEEDER_ID` | Suggested | Grid Topology | Links the resource to utility CIM-based circuit models. |
| `TRANSFORMER_ID` | Suggested | Local Topology | Used for managing secondary-side thermal constraints. |
| `OPERATIONAL_STATE` | Mandatory | Monitoring | Indicates current connectivity (CONNECTED or DISCONNECTED). |
| `W_MAX_LIMIT` | Required | Control | Dynamic active power limit (Watts) for demand management. |
| `V_REF` | Required | Autonomous Functions | Nominal voltage reference used for Volt-Var curves. |
| `SMART_INVERTER_MODEL` | Suggested | Compliance | Identifies hardware support for Phase 1, 2, or 3 functions. |

> [!NOTE]
> `W_MAX_LIMIT` and `OPERATIONAL_STATE` are dynamic attributes that reflect the real-time status of the resource.

#### Fine grained visibility and control requirements
IEEE 2030.5 allows for a more fine grained visibility and control of DERs.  This is detailed below:

*DERCapability (Hardware Limits)*

In OpenADR, you might just see MAX_POWER_EXPORT. IEEE 2030.5 expands this to define the physical "envelope" of the inverter:

* _rtgMaxW / rtgMaxVA_ : Nameplate active and apparent power ratings.
* _rtgMaxVar / rtgMaxVarNeg_: Max reactive power (absorbing and injecting).
* _rtgMinPF_: Minimum power factor capability.
* _rtgVNom_: Nominal voltage rating (critical for Rule 21 autonomous curves).
* _rtgMaxChargeRateW_: For storage, the maximum rate at which the battery can charge.

*DERStatus (Real-time Health)
While OpenADR reports USAGE, IEEE 2030.5 provides detailed operational states required for grid safety:

* _inverterStatus_: Enumerations for CONNECTED, OFF, FAULT, or STARTING_UP.
* _genConnectStatus_: Specifically for the generator/PV side connection state.
* _localControlModeStatus_: Indicates if the device is being controlled by the utility, the local owner, or an autonomous curve (e.g., LOCAL, REMOTE).
* _alarmStatus_: A 32-bit bitmap that flags specific grid faults like OVER_VOLTAGE, UNDER_FREQUENCY, or VOLTAGE_IMBALANCE.

*DERSettings (Active Configuration)*
These represent the "active" ruleset the device is currently following, which OpenADR usually treats as an opaque "Event":

* _setWMax_: The current active power limit (curtailment setpoint).
* _setGradW_: The default ramp rate (how fast the device changes output).
* _setSoftStartGradW_: The ramp rate used specifically when reconnecting after a grid fault.
* _setVRef_: The active voltage setpoint used for Volt-Var regulation.

---
# Appendix : Data exchange proposal for high frequency DERMS observation and control

DERMS (Distributed Energy Resource Management System) is a system that manages the operation of distributed energy resources (DERs) in a power grid. It is used to monitor and control the operation of DERs in real-time to ensure grid stability and reliability.

To implement high-frequency monitoring (second granularity) for DERMS while managing data load, we utilize Exception-Based Reporting (also known as "Report by Exception").

In this model, the end resource only pushes a Report if the voltage or power exceeds a pre-defined deadband. Similarly, the DERMS only sends a Control Event if it needs to correct an out-of-tolerance state, such as a voltage spike.

1. Schema Extensions for Tolerance-Based Monitoring
We extend the payloadType and attributes to define the "Tolerance" or "Deadband" rules.

New Payload Types:

* *VOLTAGE_MONITOR*: High-frequency voltage reading.
* *VOLTAGE_UPPER_LIMIT*: The threshold above which a control action is triggered.
* *VOLTAGE_LOWER_LIMIT*: The threshold below which a control action is triggered.

New Attributes:

* *REPORT_DEADBAND*: The percentage change required to trigger a new report (e.g., 0.5%).
* *SAMPLING_RATE*: Set to a high frequency such as 1S (1 second).

2. The High-Frequency Control Event (DERMS to Inverter)
This event defines the "Safe Zone." If the voltage stays between 235V and 245V, the Inverter follows its local curve. If it hits the limit, the DERMS sends a DISPATCH_SETPOINT to curtail generation immediately.

```JSON
{
  "objectType": "EVENT",
  "programID": "prog-derms-fast-2026",
  "eventName": "Voltage_Regulation_Fast_Control",
  "priority": 0,
  "payloadDescriptors": [
    { "objectType": "EVENT_PAYLOAD_DESCRIPTOR", "payloadType": "VOLTAGE_UPPER_LIMIT", "units": "VOLTS" },
    { "objectType": "EVENT_PAYLOAD_DESCRIPTOR", "payloadType": "DISPATCH_SETPOINT", "units": "KW" }
  ],
  "attributes": [
    { "type": "REPORT_DEADBAND", "values": [0.5] },
    { "type": "SAMPLING_RATE", "values": ["1S"] }
  ],
  "intervals": [
    {
      "id": 500,
      "intervalPeriod": { "start": "2026-03-31T15:40:00Z", "duration": "PT5M" },
      "payloads": [
        { "type": "VOLTAGE_UPPER_LIMIT", "values": [245.0] },
        { "type": "DISPATCH_SETPOINT", "values": [0.0] }
      ]
    }
  ]
}
```

3. The Exception-Based Report (Inverter to DERMS)
To avoid sending 3,600 readings per hour, the Inverter only reports when a violation occurs. In this example, the voltage spiked to 246.2V at 15:42:05.

```JSON
{
  "objectType": "REPORT",
  "reportName": "Voltage_Violation_Telemetry",
  "eventID": "Voltage_Regulation_Fast_Control",
  "payloadDescriptors": [
    { "objectType": "REPORT_PAYLOAD_DESCRIPTOR", "payloadType": "VOLTAGE_MONITOR", "units": "VOLTS" },
    { "objectType": "REPORT_PAYLOAD_DESCRIPTOR", "payloadType": "USAGE", "units": "KWH" }
  ],
  "resources": [
    {
      "resourceName": "INVERTER_MASK_01",
      "intervals": [
        {
          "id": 8821,
          "intervalPeriod": { "start": "2026-03-31T15:42:05.123Z", "duration": "PT1S" },
          "payloads": [
            { "type": "VOLTAGE_MONITOR", "values": [246.2] },
            { "type": "DATA_QUALITY", "values": ["BAD"] }
          ]
        }
      ]
    }
  ]
} 
```