# Energy Catalogue

## Overview

Structured listings of available energy resources, services, or offerings published by providers. Catalogues represent the "offer" side of energy transactions, detailing what is available, in what quantities, at what locations, during which times, at what prices.

## Key Points

- **Purpose**: Standardized format for publishing supply that matches with demand intents
- **Structure**: Items (resources/services) + Offers (pricing/terms)
- **Action**: Returned through Beckn Protocol `on_discover` responses

## Catalogue Components

**Items**
- Resource identity and specifications
- Location and availability
- Technical attributes
- Ratings and reviews

**Offers**
- Pricing models (per-kWh, time-of-use, subscription)
- Payment methods
- Validity periods
- Fees and charges

## Examples

**EV Charging Catalogue**
```json
{
  "items": [{
    "id": "ev-charger-ccs2-001",
    "connectorType": "CCS2",
    "maxPowerKW": 60,
    "location": {"coordinates": [77.5946, 12.9716]},
    "status": "Available"
  }],
  "offers": [{
    "price": {"value": 18.0, "currency": "INR", "per": "KWH"},
    "paymentMethods": ["UPI", "CreditCard"]
  }]
}
```

**P2P Solar Export Catalogue**
```json
{
  "items": [{
    "id": "excess-solar-export-afternoon",
    "energySource": "solar",
    "avgExportCapacity": "3kW",
    "availabilityWindow": {"start": "10:00", "end": "16:00"},
    "greenCertified": true
  }],
  "offers": [{
    "price": {"value": 5.50, "currency": "INR", "per": "KWH"},
    "minimumPurchase": "5kWh"
  }]
}
```

## Learn More

For comprehensive documentation, see [Energy Catalogue - DEG Architecture](https://github.com/Beckn-One/DEG/blob/main/architecture/Energy%20catalogue.md).
