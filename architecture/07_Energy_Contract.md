# Energy Contract

## Overview

A formalized agreement that emerges when an energy intent successfully matches with a catalogue offering. Contracts define the boundaries of interactions between parties, specifying who is transacting, what is being exchanged, under what terms, and how fulfillment will occur.

## Key Points

- **Formation**: Intent + Catalogue = Contract
- **Components**: Energy intent (the ask) + Energy catalogue (the offer)
- **Action**: Established through Beckn Protocol `confirm` and `on_confirm`
- **Fundamental Loop**: Intent matched with catalogue, forming a contract


## Example

**Confirmed EV Charging Session**
```json
{
  "orderStatus": "CONFIRMED",
  "orderNumber": "ORD-2025-001",
  "seller": "ecopower-charging",
  "buyer": "user-123",
  "orderValue": {"currency": "INR", "value": 128.64},
  "orderItems": [{
    "item": "ev-charger-ccs2-001",
    "quantity": 5.0
  }],
  "fulfillment": {"status": "PENDING"}
}
```

## Contract Lifecycle

1. **Formation**: discover → select → init → confirm
2. **Execution**: update (start) → track → update (end)
3. **Settlement**: verification → payment → receipt

## Learn More

For comprehensive documentation, see [Energy Contract - DEG Architecture](https://github.com/Beckn-One/DEG/blob/main/architecture/Energy%20contract.md).
